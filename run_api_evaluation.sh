#!/bin/bash

# HumanEvalPack Fix API模型评估脚本
# 专门用于测试商用API模型

set -e

# 默认参数
API_KEY="sk-8t4sGAakvPVKfFLn9801056499284a66B31aC07b1f9907F3"
API_PROVIDER="custom"
MODEL_NAME="gpt-4o-mini"
LANGUAGE="python"
SAMPLES=""
OUTPUT_DIR="results"
SETUP_ENV=true

# 显示帮助信息
show_help() {
    echo "HumanEvalPack Fix API模型评估脚本"
    echo ""
    echo "使用方法:"
    echo "  ./run_api_evaluation.sh --api-key <API密钥> [选项]"
    echo ""
    echo "必需参数:"
    echo "  --api-key         API密钥"
    echo ""
    echo "选项:"
    echo "  --provider        API提供商 (默认: custom)"
    echo "                    支持: openai, anthropic, custom, deepseek, zhipu"
    echo "  --model           模型名称 (默认: gpt-3.5-turbo)"
    echo "  -l, --language    编程语言 (默认: python)"
    echo "                    支持: python, js, java, go, cpp, rust"
    echo "  -s, --samples     测试样本数量 (默认: 全部164个样本)"
    echo "  -o, --output      输出目录 (默认: results)"
    echo "  --no-setup        跳过环境设置"
    echo "  -h, --help        显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  # 使用你的API密钥测试"
    echo "  ./run_api_evaluation.sh --api-key sk-8t4sGAakvPVKfFLn9801056499284a66B31aC07b1f9907F3"
    echo ""
    echo "  # 只测试前10个样本"
    echo "  ./run_api_evaluation.sh --api-key your-key -s 10"
    echo ""
    echo "  # 测试JavaScript代码修复"
    echo "  ./run_api_evaluation.sh --api-key your-key -l js"
    echo ""
    echo "  # 使用OpenAI官方API"
    echo "  ./run_api_evaluation.sh --api-key your-openai-key --provider openai --model gpt-4"
    echo ""
    echo "  # 使用Claude API"
    echo "  ./run_api_evaluation.sh --api-key your-claude-key --provider anthropic --model claude-3-sonnet-20240229"
}

# 解析命令行参数
while [[ $# -gt 0 ]]; do
    case $1 in
        --api-key)
            API_KEY="$2"
            shift 2
            ;;
        --provider)
            API_PROVIDER="$2"
            shift 2
            ;;
        --model)
            MODEL_NAME="$2"
            shift 2
            ;;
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
            echo "错误: 多余的参数 $1"
            show_help
            exit 1
            ;;
    esac
done

# 检查必需参数
if [[ -z "$API_KEY" ]]; then
    echo "错误: 缺少 --api-key 参数"
    show_help
    exit 1
fi

echo "🚀 开始HumanEvalPack Fix API模型评估..."
echo "🔑 API提供商: $API_PROVIDER"
echo "🤖 模型名称: $MODEL_NAME"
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
    python3 -m pip install datasets huggingface_hub pandas numpy requests --quiet
    
    # 创建输出目录
    mkdir -p "$OUTPUT_DIR"
    
    echo "✅ 环境设置完成"
    echo ""
fi

# 构建命令
CMD="python3 model_integration.py --use-api --api-key \"$API_KEY\" --api-provider $API_PROVIDER --model-name \"$MODEL_NAME\" --language $LANGUAGE --output-dir \"$OUTPUT_DIR\""

if [[ -n "$SAMPLES" ]]; then
    CMD="$CMD --samples $SAMPLES"
fi

echo "🧪 开始API评估..."
echo "执行命令: $CMD"
echo ""

# 执行评估
eval $CMD

# 检查执行结果
if [[ $? -eq 0 ]]; then
    echo ""
    echo "🎉 API评估完成!"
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
    echo "❌ API评估失败，请检查错误信息"
    echo ""
    echo "🔍 常见问题排查:"
    echo "  1. 检查API密钥是否正确"
    echo "  2. 检查网络连接是否正常"
    echo "  3. 检查API提供商和模型名称是否匹配"
    echo "  4. 检查API额度是否充足"
    exit 1
fi
