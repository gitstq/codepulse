#!/bin/bash
# CodePulse 测试脚本

echo "🧪 开始测试 CodePulse..."

cd /workspace/codepulse

echo "📦 安装依赖..."
pip install -r requirements.txt -q

echo "🔍 运行代码分析..."
python codepulse.py --dir ./src

echo "📊 生成JSON报告..."
python codepulse.py --dir ./src --format json --output test_report.json

echo "📝 生成Markdown报告..."
python codepulse.py --dir ./src --format markdown --output test_report.md

echo "✅ 测试完成！"
