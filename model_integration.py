#!/usr/bin/env python3
"""
HumanEvalPack Fix 模型集成接口
支持自定义模型的代码修复测试
"""

import json
import logging
import time
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BaseCodeFixModel(ABC):
    """代码修复模型基类"""
    
    @abstractmethod
    def load_model(self) -> bool:
        """加载模型，返回是否成功"""
        pass
    
    @abstractmethod
    def fix_code(self, buggy_code: str, instruction: str, bug_type: str) -> str:
        """修复代码，返回修复后的代码"""
        pass
    
    @abstractmethod
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        pass

class CustomModel(BaseCodeFixModel):
    """自定义模型接口 - 用户需要实现这个类"""
    
    def __init__(self, model_path: str, **kwargs):
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self.config = kwargs
        
    def load_model(self) -> bool:
        """
        加载你们的模型
        请在这里实现你们的模型加载逻辑
        """
        try:
            # TODO: 替换为你们的模型加载代码
            # 示例:
            # from your_model_package import YourModel, YourTokenizer
            # self.tokenizer = YourTokenizer.from_pretrained(self.model_path)
            # self.model = YourModel.from_pretrained(self.model_path)
            
            logger.info(f"加载模型: {self.model_path}")
            # 这里是示例代码，请替换为实际的模型加载
            logger.info("✅ 模型加载成功")
            return True
            
        except Exception as e:
            logger.error(f"❌ 模型加载失败: {e}")
            return False
    
    def fix_code(self, buggy_code: str, instruction: str, bug_type: str) -> str:
        """
        使用你们的模型修复代码
        请在这里实现你们的代码修复逻辑
        """
        try:
            # TODO: 替换为你们的代码修复逻辑
            # 示例:
            # prompt = self._build_prompt(buggy_code, instruction, bug_type)
            # inputs = self.tokenizer.encode(prompt, return_tensors="pt")
            # outputs = self.model.generate(inputs, max_length=512, temperature=0.1)
            # fixed_code = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            # return self._extract_code(fixed_code)
            
            # 这里是示例代码，请替换为实际的修复逻辑
            logger.info(f"修复 {bug_type} 类型的bug...")
            
            # 简单示例：如果是missing logic且缺少abs，就添加abs
            if bug_type == "missing logic" and "distance = elem - elem2" in buggy_code:
                fixed_code = buggy_code.replace("distance = elem - elem2", "distance = abs(elem - elem2)")
                return fixed_code
            
            # 其他情况返回原代码（表示修复失败）
            return buggy_code
            
        except Exception as e:
            logger.error(f"❌ 代码修复失败: {e}")
            return buggy_code
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return {
            "model_name": "CustomModel",
            "model_path": self.model_path,
            "config": self.config
        }
    
    def _build_prompt(self, buggy_code: str, instruction: str, bug_type: str) -> str:
        """构建提示词 - 根据你们的模型需求调整"""
        prompt = f"""请修复以下代码中的bug:

Bug类型: {bug_type}
任务描述: {instruction}

有bug的代码:
{buggy_code}

修复后的代码:"""
        return prompt
    
    def _extract_code(self, generated_text: str) -> str:
        """从生成的文本中提取代码 - 根据你们的模型输出格式调整"""
        # 简单的代码提取逻辑，请根据实际情况调整
        if "修复后的代码:" in generated_text:
            return generated_text.split("修复后的代码:")[-1].strip()
        return generated_text.strip()

class HumanEvalFixTester:
    """HumanEvalPack Fix测试器"""
    
    def __init__(self, model: BaseCodeFixModel):
        self.model = model
        self.results = []
        
    def load_test_data(self, language: str = "python", num_samples: int = None) -> List[Dict]:
        """加载测试数据"""
        try:
            from datasets import load_dataset
            
            logger.info(f"加载 {language} 测试数据...")
            ds = load_dataset("bigcode/humanevalpack", language)["test"]
            
            # 如果指定了样本数量，只取前N个
            if num_samples:
                samples = []
                for i, item in enumerate(ds):
                    if i >= num_samples:
                        break
                    samples.append(dict(item))
                return samples
            else:
                return [dict(item) for item in ds]
                
        except Exception as e:
            logger.error(f"❌ 加载数据失败: {e}")
            return []
    
    def execute_code_test(self, code: str, test_code: str, entry_point: str) -> tuple:
        """执行代码测试"""
        try:
            full_code = f"{code}\n\n{test_code}"
            
            temp_file = Path("temp_test.py")
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(full_code)
            
            result = subprocess.run([sys.executable, str(temp_file)], 
                                  capture_output=True, text=True, timeout=10)
            
            temp_file.unlink(missing_ok=True)
            
            return result.returncode == 0, result.stdout, result.stderr
            
        except subprocess.TimeoutExpired:
            return False, "", "Timeout"
        except Exception as e:
            return False, "", str(e)
    
    def test_single_sample(self, sample: Dict) -> Dict:
        """测试单个样本"""
        # 提取信息
        task_id = sample['task_id']
        declaration = sample['declaration']
        buggy_code = sample['buggy_solution']
        canonical_solution = sample['canonical_solution']
        bug_type = sample['bug_type']
        test_code = sample['test']
        entry_point = sample['entry_point']
        instruction = sample['instruction']
        
        # 测试原始buggy代码
        buggy_pass, buggy_stdout, buggy_stderr = self.execute_code_test(
            declaration + buggy_code, test_code, entry_point
        )
        
        # 使用模型修复代码
        fixed_code = self.model.fix_code(buggy_code, instruction, bug_type)
        
        # 测试修复后的代码
        fixed_pass, fixed_stdout, fixed_stderr = self.execute_code_test(
            declaration + fixed_code, test_code, entry_point
        )
        
        # 测试标准答案
        canonical_pass, canonical_stdout, canonical_stderr = self.execute_code_test(
            declaration + canonical_solution, test_code, entry_point
        )
        
        return {
            "task_id": task_id,
            "bug_type": bug_type,
            "failure_symptoms": sample['failure_symptoms'],
            "buggy_pass": buggy_pass,
            "fixed_pass": fixed_pass,
            "canonical_pass": canonical_pass,
            "fix_successful": not buggy_pass and fixed_pass,
            "buggy_code": buggy_code,
            "fixed_code": fixed_code,
            "canonical_solution": canonical_solution,
            "test_passed": fixed_pass,
            "error_info": {
                "buggy_stderr": buggy_stderr if buggy_stderr else None,
                "fixed_stderr": fixed_stderr if fixed_stderr else None
            }
        }
    
    def run_evaluation(self, language: str = "python", num_samples: int = None, 
                      output_dir: str = "results") -> Dict:
        """运行完整评估"""
        # 加载模型
        if not self.model.load_model():
            raise Exception("模型加载失败")
        
        # 加载测试数据
        test_data = self.load_test_data(language, num_samples)
        if not test_data:
            raise Exception("测试数据加载失败")
        
        logger.info(f"开始评估 {len(test_data)} 个样本...")
        
        # 测试每个样本
        self.results = []
        for i, sample in enumerate(test_data, 1):
            logger.info(f"测试样本 {i}/{len(test_data)}: {sample['task_id']}")
            try:
                result = self.test_single_sample(sample)
                self.results.append(result)
            except Exception as e:
                logger.error(f"测试样本失败: {e}")
                continue
        
        # 计算统计信息
        stats = self._calculate_statistics()
        
        # 保存结果
        self._save_results(output_dir, language, stats)
        
        return stats
    
    def _calculate_statistics(self) -> Dict:
        """计算统计信息"""
        total = len(self.results)
        successful_fixes = sum(1 for r in self.results if r['fix_successful'])
        failed_fixes = sum(1 for r in self.results if not r['fix_successful'])
        already_correct = sum(1 for r in self.results if r['buggy_pass'])
        
        # 按bug类型统计
        bug_type_stats = {}
        for result in self.results:
            bug_type = result['bug_type']
            if bug_type not in bug_type_stats:
                bug_type_stats[bug_type] = {'total': 0, 'fixed': 0}
            bug_type_stats[bug_type]['total'] += 1
            if result['fix_successful']:
                bug_type_stats[bug_type]['fixed'] += 1
        
        success_rate = (successful_fixes / (total - already_correct) * 100) if total > already_correct else 0
        
        return {
            "model_info": self.model.get_model_info(),
            "evaluation_summary": {
                "total_samples": total,
                "successful_fixes": successful_fixes,
                "failed_fixes": failed_fixes,
                "already_correct": already_correct,
                "success_rate_percent": round(success_rate, 2)
            },
            "bug_type_analysis": bug_type_stats,
            "detailed_results": self.results
        }
    
    def _save_results(self, output_dir: str, language: str, stats: Dict):
        """保存结果到文件"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        
        # 保存完整结果
        results_file = output_path / f"{language}_evaluation_results_{timestamp}.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)
        
        # 保存简化统计
        summary_file = output_path / f"{language}_summary_{timestamp}.json"
        summary = {
            "model": stats["model_info"]["model_name"],
            "language": language,
            "timestamp": timestamp,
            "summary": stats["evaluation_summary"],
            "bug_type_performance": {
                bt: f"{data['fixed']}/{data['total']} ({data['fixed']/data['total']*100:.1f}%)"
                for bt, data in stats["bug_type_analysis"].items()
            }
        }
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ 评估完成")
        logger.info(f"📄 完整结果: {results_file}")
        logger.info(f"📊 统计摘要: {summary_file}")
        logger.info(f"🎯 总体成功率: {stats['evaluation_summary']['success_rate_percent']:.1f}%")

def main():
    """主函数 - 支持本地模型和API模型"""
    import argparse
    
    parser = argparse.ArgumentParser(description="HumanEvalPack Fix 模型评估")
    parser.add_argument("--model-path", help="本地模型路径（用于本地模型）")
    parser.add_argument("--api-key", help="API密钥（用于API模型）")
    parser.add_argument("--api-provider", default="custom", 
                       help="API提供商 (openai/anthropic/custom等)")
    parser.add_argument("--model-name", default="gpt-3.5-turbo", 
                       help="API模型名称")
    parser.add_argument("--use-api", action="store_true", 
                       help="使用API模型而不是本地模型")
    parser.add_argument("--language", default="python", help="编程语言")
    parser.add_argument("--samples", type=int, help="测试样本数量（不指定则测试全部）")
    parser.add_argument("--output-dir", default="results", help="输出目录")
    
    args = parser.parse_args()
    
    # 创建模型实例
    if args.use_api or args.api_key:
        # 使用API模型
        if not args.api_key:
            logger.error("❌ 使用API模型需要提供 --api-key 参数")
            sys.exit(1)
        
        try:
            from api_config import create_model_from_config
            model = create_model_from_config(
                api_key=args.api_key,
                provider=args.api_provider,
                model_name=args.model_name
            )
            logger.info(f"✅ 创建API模型: {args.api_provider}/{args.model_name}")
        except ImportError:
            logger.error("❌ 无法导入API模型，请确保api_model.py和api_config.py存在")
            sys.exit(1)
        except Exception as e:
            logger.error(f"❌ 创建API模型失败: {e}")
            sys.exit(1)
    else:
        # 使用本地模型
        if not args.model_path:
            logger.error("❌ 使用本地模型需要提供 --model-path 参数")
            sys.exit(1)
        
        model = CustomModel(args.model_path)
        logger.info(f"✅ 创建本地模型: {args.model_path}")
    
    # 创建测试器
    tester = HumanEvalFixTester(model)
    
    # 运行评估
    try:
        stats = tester.run_evaluation(
            language=args.language,
            num_samples=args.samples,
            output_dir=args.output_dir
        )
    except Exception as e:
        logger.error(f"❌ 评估失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
