#!/bin/bash

# HumanEvalPack Fix 一键评估脚本
# 使用方法: ./run_evaluation.sh [模型路径] [可选参数]

set -e

# 默认参数
MODEL_PATH=""
LANGUAGE="python"
SAMPLES=""
OUTPUT_DIR="results"
SETUP_ENV=true

# 显示帮助信息
show_help() {
    echo "HumanEvalPack Fix 一键评估脚本"
    echo ""
    echo "使用方法:"
    echo "  ./run_evaluation.sh <模型路径> [选项]"
    echo ""
    echo "参数:"
    echo "  模型路径          必需，你们的模型路径"
    echo ""
    echo "选项:"
    echo "  -l, --language    编程语言 (默认: python)"
    echo "                    支持: python, js, java, go, cpp, rust"
    echo "  -s, --samples     测试样本数量 (默认: 全部164个样本)"
    echo "  -o, --output      输出目录 (默认: results)"
    echo "  --no-setup        跳过环境设置"
    echo "  -h, --help        显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  # 使用默认设置评估Python代码修复"
    echo "  ./run_evaluation.sh /path/to/your/model"
    echo ""
    echo "  # 只测试前10个样本"
    echo "  ./run_evaluation.sh /path/to/your/model -s 10"
    echo ""
    echo "  # 测试JavaScript代码修复"
    echo "  ./run_evaluation.sh /path/to/your/model -l js"
    echo ""
    echo "  # 自定义输出目录"
    echo "  ./run_evaluation.sh /path/to/your/model -o my_results"
}

# 解析命令行参数
while [[ $# -gt 0 ]]; do
    case $1 in
        -l|--language)
            LANGUAGE="$2"
            shift 2
            ;;
        -s|--samples)
            SAMPLES="$2"
            shift 2
            ;;
        -o|--output)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        --no-setup)
            SETUP_ENV=false
            shift
            ;;
        -h|--help)
            show_help
            exit 0
            ;;
        -*)
            echo "未知选项: $1"
            show_help
            exit 1
            ;;
        *)
            if [[ -z "$MODEL_PATH" ]]; then
                MODEL_PATH="$1"
            else
                echo "错误: 多余的参数 $1"
                show_help
                exit 1
            fi
            shift
            ;;
    esac
done

# 检查必需参数
if [[ -z "$MODEL_PATH" ]]; then
    echo "错误: 缺少模型路径参数"
    show_help
    exit 1
fi

# 检查模型路径是否存在
if [[ ! -e "$MODEL_PATH" ]]; then
    echo "警告: 模型路径不存在: $MODEL_PATH"
    echo "请确保路径正确，或者这是一个模型标识符"
fi

echo "🚀 开始HumanEvalPack Fix评估..."
echo "📁 模型路径: $MODEL_PATH"
echo "🔤 编程语言: $LANGUAGE"
echo "📊 样本数量: ${SAMPLES:-全部}"
echo "📂 输出目录: $OUTPUT_DIR"
echo ""

# 环境设置
if [[ "$SETUP_ENV" == true ]]; then
    echo "🔧 设置环境..."
    
    # 检查Python
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python3 未安装"
        exit 1
    fi
    
    # 安装依赖
    echo "📦 安装依赖包..."
    python3 -m pip install datasets huggingface_hub pandas numpy --quiet
    
    # 创建输出目录
    mkdir -p "$OUTPUT_DIR"
    
    echo "✅ 环境设置完成"
    echo ""
fi

# 构建命令
CMD="python3 model_integration.py --model-path \"$MODEL_PATH\" --language $LANGUAGE --output-dir \"$OUTPUT_DIR\""

if [[ -n "$SAMPLES" ]]; then
    CMD="$CMD --samples $SAMPLES"
fi

echo "🧪 开始评估..."
echo "执行命令: $CMD"
echo ""

# 执行评估
eval $CMD

# 检查执行结果
if [[ $? -eq 0 ]]; then
    echo ""
    echo "🎉 评估完成!"
    echo "📂 结果保存在: $OUTPUT_DIR"
    echo ""
    echo "📋 查看结果文件:"
    ls -la "$OUTPUT_DIR"/*.json 2>/dev/null | tail -2
    echo ""
    echo "💡 提示:"
    echo "  - 完整结果文件包含所有测试详情"
    echo "  - 摘要文件包含统计信息"
    echo "  - 可以使用 analyze_results.py 进一步分析结果"
else
    echo ""
    echo "❌ 评估失败，请检查错误信息"
    exit 1
fi
