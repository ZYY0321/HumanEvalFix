#!/usr/bin/env python3
"""
分析HumanEvalPack Fix测试结果的统计脚本
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import argparse
from collections import Counter

def load_results(results_file):
    """加载测试结果"""
    with open(results_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def analyze_results(results):
    """分析测试结果"""
    df = pd.DataFrame(results)
    
    print("📊 HumanEvalPack Fix 测试结果分析")
    print("=" * 50)
    
    # 基本统计
    total_samples = len(results)
    successful_fixes = sum(1 for r in results if r['fix_successful'])
    failed_fixes = sum(1 for r in results if not r['fix_successful'])
    already_correct = sum(1 for r in results if r['buggy_pass'])
    
    print(f"📈 总体统计:")
    print(f"  总样本数: {total_samples}")
    print(f"  成功修复: {successful_fixes}")
    print(f"  修复失败: {failed_fixes}")
    print(f"  原本正确: {already_correct}")
    
    if total_samples > already_correct:
        success_rate = successful_fixes / (total_samples - already_correct) * 100
        print(f"  修复成功率: {success_rate:.1f}%")
    else:
        print(f"  修复成功率: N/A (所有样本都是正确的)")
    
    print()
    
    # 按bug类型分析
    print("🐛 按Bug类型分析:")
    bug_type_stats = {}
    for result in results:
        bug_type = result['bug_type']
        if bug_type not in bug_type_stats:
            bug_type_stats[bug_type] = {'total': 0, 'fixed': 0}
        bug_type_stats[bug_type]['total'] += 1
        if result['fix_successful']:
            bug_type_stats[bug_type]['fixed'] += 1
    
    for bug_type, stats in bug_type_stats.items():
        success_rate = stats['fixed'] / stats['total'] * 100 if stats['total'] > 0 else 0
        print(f"  {bug_type}: {stats['fixed']}/{stats['total']} ({success_rate:.1f}%)")
    
    print()
    
    # 详细结果
    print("📋 详细结果:")
    for i, result in enumerate(results, 1):
        status = "✅ 成功" if result['fix_successful'] else "❌ 失败"
        print(f"  {i}. {result['task_id']} ({result['bug_type']}) - {status}")
    
    return {
        'total_samples': total_samples,
        'successful_fixes': successful_fixes,
        'failed_fixes': failed_fixes,
        'already_correct': already_correct,
        'success_rate': success_rate if total_samples > already_correct else 0,
        'bug_type_stats': bug_type_stats
    }

def create_visualization(results, stats, output_dir="results"):
    """创建可视化图表"""
    try:
        import matplotlib.pyplot as plt
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
        
        # 1. 总体成功率饼图
        labels = ['成功修复', '修复失败']
        sizes = [stats['successful_fixes'], stats['failed_fixes']]
        colors = ['#2ecc71', '#e74c3c']
        
        ax1.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        ax1.set_title('总体修复成功率')
        
        # 2. 按bug类型的成功率柱状图
        bug_types = list(stats['bug_type_stats'].keys())
        success_rates = [stats['bug_type_stats'][bt]['fixed'] / stats['bug_type_stats'][bt]['total'] * 100 
                        for bt in bug_types]
        
        bars = ax2.bar(bug_types, success_rates, color=['#3498db', '#9b59b6', '#f39c12'])
        ax2.set_title('各Bug类型修复成功率')
        ax2.set_ylabel('成功率 (%)')
        ax2.set_ylim(0, 100)
        
        # 添加数值标签
        for bar, rate in zip(bars, success_rates):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{rate:.1f}%', ha='center', va='bottom')
        
        # 3. 各bug类型样本数量
        sample_counts = [stats['bug_type_stats'][bt]['total'] for bt in bug_types]
        ax3.bar(bug_types, sample_counts, color=['#1abc9c', '#34495e', '#e67e22'])
        ax3.set_title('各Bug类型样本数量')
        ax3.set_ylabel('样本数')
        
        # 4. 成功vs失败对比
        categories = ['总样本', '成功修复', '修复失败']
        values = [stats['total_samples'], stats['successful_fixes'], stats['failed_fixes']]
        colors_bar = ['#95a5a6', '#2ecc71', '#e74c3c']
        
        bars = ax4.bar(categories, values, color=colors_bar)
        ax4.set_title('修复结果统计')
        ax4.set_ylabel('数量')
        
        # 添加数值标签
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                    f'{value}', ha='center', va='bottom')
        
        plt.tight_layout()
        
        # 保存图表
        output_path = Path(output_dir) / "fix_results_analysis.png"
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"📊 可视化图表保存到: {output_path}")
        
        # 显示图表（如果在支持的环境中）
        try:
            plt.show()
        except:
            print("💡 提示: 如果要查看图表，请在支持GUI的环境中运行")
            
    except ImportError:
        print("⚠️  matplotlib未安装，跳过可视化")
    except Exception as e:
        print(f"⚠️  创建可视化时出错: {e}")

def save_detailed_report(results, stats, output_file):
    """保存详细报告"""
    report = {
        "summary": {
            "total_samples": stats['total_samples'],
            "successful_fixes": stats['successful_fixes'],
            "failed_fixes": stats['failed_fixes'],
            "already_correct": stats['already_correct'],
            "success_rate_percent": round(stats['success_rate'], 1)
        },
        "bug_type_analysis": stats['bug_type_stats'],
        "detailed_results": results
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"📄 详细报告保存到: {output_file}")

def main():
    parser = argparse.ArgumentParser(description="分析HumanEvalPack Fix测试结果")
    parser.add_argument("results_file", help="测试结果JSON文件路径")
    parser.add_argument("--output-dir", default="results", help="输出目录")
    parser.add_argument("--no-viz", action="store_true", help="不创建可视化图表")
    
    args = parser.parse_args()
    
    # 加载结果
    results = load_results(args.results_file)
    
    # 分析结果
    stats = analyze_results(results)
    
    # 创建可视化
    if not args.no_viz:
        create_visualization(results, stats, args.output_dir)
    
    # 保存详细报告
    output_file = Path(args.output_dir) / f"detailed_analysis_{Path(args.results_file).stem}.json"
    save_detailed_report(results, stats, output_file)

if __name__ == "__main__":
    main()
