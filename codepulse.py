#!/usr/bin/env python3
import os
import sys
import click
import yaml
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
import re

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    COLOR_ENABLED = True
except ImportError:
    COLOR_ENABLED = False
    class Fore:
        GREEN = RED = YELLOW = BLUE = CYAN = MAGENTA = WHITE = RESET = ''
    class Style:
        BRIGHT = RESET_ALL = DIM = ''

LANGUAGE_EXTENSIONS = {
    'Python': ['.py', '.pyw', '.pyx'],
    'JavaScript': ['.js', '.jsx', '.mjs'],
    'TypeScript': ['.ts', '.tsx'],
    'Java': ['.java'],
    'C': ['.c', '.h'],
    'C++': ['.cpp', '.hpp', '.cc', '.cxx'],
    'C#': ['.cs'],
    'Go': ['.go'],
    'Rust': ['.rs'],
    'Ruby': ['.rb'],
    'PHP': ['.php'],
    'Swift': ['.swift'],
    'Kotlin': ['.kt', '.kts'],
    'Scala': ['.scala'],
    'Shell': ['.sh', '.bash', '.zsh'],
    'PowerShell': ['.ps1', '.psm1'],
    'HTML': ['.html', '.htm'],
    'CSS': ['.css', '.scss', '.sass', '.less'],
    'JSON': ['.json'],
    'YAML': ['.yaml', '.yml'],
    'Markdown': ['.md', '.markdown'],
    'SQL': ['.sql'],
    'XML': ['.xml'],
    'R': ['.r', '.R'],
    'MATLAB': ['.m'],
    'Perl': ['.pl', '.pm'],
    'Lua': ['.lua'],
    'Haskell': ['.hs'],
    'Elixir': ['.ex', '.exs'],
    'Clojure': ['.clj'],
    'Erlang': ['.erl'],
    'Vue': ['.vue'],
    'Svelte': ['.svelte'],
    'Dockerfile': ['Dockerfile'],
    'Makefile': ['Makefile', '.mk'],
    'Gradle': ['.gradle'],
    'CMake': ['CMakeLists.txt', '.cmake'],
    'Terraform': ['.tf'],
    'Vue': ['.vue'],
    'Svelte': ['.svelte'],
}

def get_language(filename: str) -> str:
    """根据文件扩展名确定编程语言"""
    ext = os.path.splitext(filename)[1]
    if filename == 'Dockerfile':
        return 'Dockerfile'
    if filename == 'Makefile' or filename.endswith('.mk'):
        return 'Makefile'
    for lang, extensions in LANGUAGE_EXTENSIONS.items():
        if ext in extensions:
            return lang
    return None

def count_file_lines(filepath: str) -> Tuple[int, int, int]:
    """计算文件的行数（总行数、代码行数、注释行数）"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
    except:
        return 0, 0, 0
    
    total_lines = len(lines)
    code_lines = 0
    comment_lines = 0
    in_multiline_comment = False
    
    for line in lines:
        stripped = line.strip()
        
        if not stripped:
            continue
            
        if stripped.startswith('"""') or stripped.startswith("'''"):
            if stripped.count('"""') == 2 or stripped.count("'''") == 2:
                comment_lines += 1
            else:
                in_multiline_comment = not in_multiline_comment
                comment_lines += 1
        elif in_multiline_comment:
            comment_lines += 1
        elif stripped.startswith('#'):
            comment_lines += 1
        elif stripped.startswith('//'):
            comment_lines += 1
        else:
            code_lines += 1
    
    return total_lines, code_lines, comment_lines

def analyze_directory(directory: str, exclude_dirs: List[str] = None) -> Dict:
    """分析目录并返回统计信息"""
    if exclude_dirs is None:
        exclude_dirs = ['node_modules', '.git', '__pycache__', 'venv', '.venv', 'env', '.env', 'dist', 'build', 'target', '.idea', '.vscode']
    
    stats = {
        'total_files': 0,
        'total_lines': 0,
        'code_lines': 0,
        'comment_lines': 0,
        'blank_lines': 0,
        'languages': {},
        'largest_files': [],
        'scan_time': datetime.now().isoformat(),
    }
    
    all_files = []
    
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.')]
        
        for filename in files:
            if filename.startswith('.'):
                continue
                
            filepath = os.path.join(root, filename)
            rel_path = os.path.relpath(filepath, directory)
            
            lang = get_language(filename)
            if lang is None:
                continue
            
            total, code, comments = count_file_lines(filepath)
            blank = total - code - comments
            file_size = os.path.getsize(filepath)
            
            stats['total_files'] += 1
            stats['total_lines'] += total
            stats['code_lines'] += code
            stats['comment_lines'] += comments
            stats['blank_lines'] += blank
            
            if lang not in stats['languages']:
                stats['languages'][lang] = {
                    'files': 0,
                    'lines': 0,
                    'code_lines': 0,
                    'comment_lines': 0,
                }
            
            stats['languages'][lang]['files'] += 1
            stats['languages'][lang]['lines'] += total
            stats['languages'][lang]['code_lines'] += code
            stats['languages'][lang]['comment_lines'] += comments
            
            all_files.append({
                'path': rel_path,
                'language': lang,
                'lines': total,
                'code_lines': code,
                'size': file_size,
            })
    
    stats['largest_files'] = sorted(all_files, key=lambda x: x['lines'], reverse=True)[:10]
    
    return stats

def print_header(title: str):
    """打印带颜色的标题"""
    if COLOR_ENABLED:
        print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 60}")
        print(f"{Fore.WHITE}{Style.BRIGHT}  {title}")
        print(f"{Fore.CYAN}{Style.BRIGHT}{'=' * 60}{Style.RESET_ALL}\n")
    else:
        print(f"\n{'=' * 60}")
        print(f"  {title}")
        print(f"{'=' * 60}\n")

def print_stats_table(stats: Dict):
    """打印统计表格"""
    print_header("📊 代码统计总览")
    
    if COLOR_ENABLED:
        print(f"  {Fore.GREEN}总文件数: {Fore.WHITE}{stats['total_files']}")
        print(f"  {Fore.GREEN}总代码行数: {Fore.WHITE}{stats['code_lines']}")
        print(f"  {Fore.YELLOW}注释行数: {Fore.WHITE}{stats['comment_lines']}")
        print(f"  {Fore.WHITE}空行数: {Fore.GREEN}{stats['blank_lines']}")
        print(f"  {Fore.CYAN}总行数: {Fore.WHITE}{stats['total_lines']}")
    else:
        print(f"  总文件数: {stats['total_files']}")
        print(f"  总代码行数: {stats['code_lines']}")
        print(f"  注释行数: {stats['comment_lines']}")
        print(f"  空行数: {stats['blank_lines']}")
        print(f"  总行数: {stats['total_lines']}")

def print_language_stats(stats: Dict):
    """打印语言统计"""
    print_header("💻 编程语言分布")
    
    languages = stats['languages']
    if not languages:
        print("  未检测到代码文件")
        return
    
    sorted_langs = sorted(languages.items(), key=lambda x: x[1]['lines'], reverse=True)
    
    total_lines = stats['total_lines']
    
    if COLOR_ENABLED:
        print(f"  {Fore.WHITE}{'语言':<15} {'文件':<8} {'代码行':<10} {'注释行':<10} {'总行数':<10} {'占比':<8}")
        print(f"  {Fore.CYAN}{'-' * 70}")
        
        for lang, data in sorted_langs:
            percentage = (data['lines'] / total_lines * 100) if total_lines > 0 else 0
            bar = '█' * int(percentage / 5)
            print(f"  {Fore.GREEN}{lang:<15} {Fore.WHITE}{data['files']:<8} {data['code_lines']:<10} {data['comment_lines']:<10} {data['lines']:<10} {percentage:>5.1f}%")
            if bar:
                print(f"  {Fore.YELLOW}  {bar}")
    else:
        print(f"  {'语言':<15} {'文件':<8} {'代码行':<10} {'注释行':<10} {'总行数':<10} {'占比':<8}")
        print(f"  {'-' * 70}")
        
        for lang, data in sorted_langs:
            percentage = (data['lines'] / total_lines * 100) if total_lines > 0 else 0
            print(f"  {lang:<15} {data['files']:<8} {data['code_lines']:<10} {data['comment_lines']:<10} {data['lines']:<10} {percentage:>5.1f}%")

def print_large_files(stats: Dict):
    """打印最大的文件"""
    print_header("📁 最大文件 TOP 10")
    
    largest = stats['largest_files']
    if not largest:
        print("  未找到文件")
        return
    
    if COLOR_ENABLED:
        print(f"  {Fore.WHITE}{'文件路径':<40} {'语言':<12} {'代码行':<10} {'总行数':<10}")
        print(f"  {Fore.CYAN}{'-' * 75}")
        
        for f in largest:
            path = f['path'][:38] + '..' if len(f['path']) > 40 else f['path']
            print(f"  {Fore.GREEN}{path:<40} {Fore.YELLOW}{f['language']:<12} {Fore.WHITE}{f['code_lines']:<10} {f['lines']:<10}")
    else:
        print(f"  {'文件路径':<40} {'语言':<12} {'代码行':<10} {'总行数':<10}")
        print(f"  {'-' * 75}")
        
        for f in largest:
            path = f['path'][:38] + '..' if len(f['path']) > 40 else f['path']
            print(f"  {path:<40} {f['language']:<12} {f['code_lines']:<10} {f['lines']:<10}")

def generate_ascii_chart(stats: Dict) -> str:
    """生成ASCII图表"""
    languages = stats['languages']
    if not languages:
        return ""
    
    sorted_langs = sorted(languages.items(), key=lambda x: x[1]['lines'], reverse=True)[:8]
    max_lines = max(data['lines'] for _, data in sorted_langs)
    chart_width = 40
    
    lines = ["\n", "  📈 语言分布柱状图\n", "  " + "─" * (chart_width + 20) + "\n"]
    
    for lang, data in sorted_langs:
        bar_len = int((data['lines'] / max_lines) * chart_width) if max_lines > 0 else 0
        bar = '█' * bar_len
        percentage = (data['lines'] / stats['total_lines'] * 100) if stats['total_lines'] > 0 else 0
        lines.append(f"  {lang:<12} │{bar} {percentage:>5.1f}%\n")
    
    lines.append("  " + "─" * (chart_width + 20) + "\n")
    return ''.join(lines)

def export_json(stats: Dict, output_file: str):
    """导出JSON格式"""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(f"\n  ✅ JSON报告已导出: {output_file}")

def export_markdown(stats: Dict, output_file: str):
    """导出Markdown格式"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# 📊 代码统计报告\n\n")
        f.write(f"**扫描时间**: {stats['scan_time']}\n\n")
        f.write("## 总览\n\n")
        f.write(f"- **总文件数**: {stats['total_files']}\n")
        f.write(f"- **总代码行数**: {stats['code_lines']}\n")
        f.write(f"- **注释行数**: {stats['comment_lines']}\n")
        f.write(f"- **空行数**: {stats['blank_lines']}\n")
        f.write(f"- **总行数**: {stats['total_lines']}\n\n")
        
        f.write("## 语言分布\n\n")
        f.write("| 语言 | 文件数 | 代码行 | 注释行 | 总行数 | 占比 |\n")
        f.write("|------|--------|--------|--------|--------|------|\n")
        
        total = stats['total_lines']
        for lang, data in sorted(stats['languages'].items(), key=lambda x: x[1]['lines'], reverse=True):
            pct = (data['lines'] / total * 100) if total > 0 else 0
            f.write(f"| {lang} | {data['files']} | {data['code_lines']} | {data['comment_lines']} | {data['lines']} | {pct:.1f}% |\n")
        
        f.write("\n## 最大文件 TOP 10\n\n")
        f.write("| 文件 | 语言 | 代码行 | 总行数 |\n")
        f.write("|------|------|--------|--------|\n")
        for f in stats['largest_files']:
            f.write(f"| {f['path']} | {f['language']} | {f['code_lines']} | {f['lines']} |\n")
    
    print(f"\n  ✅ Markdown报告已导出: {output_file}")

@click.command()
@click.option('--dir', '-d', default='.', help='要分析的目录路径')
@click.option('--output', '-o', default=None, help='输出文件路径 (JSON/Markdown)')
@click.option('--format', '-f', type=click.Choice(['json', 'markdown', 'terminal']), default='terminal', help='输出格式')
@click.option('--exclude', '-e', multiple=True, help='排除的目录名称')
def main(dir, output, format, exclude):
    """🚀 CodePulse - 代码统计可视化工具
    
    快速分析代码库的统计信息，包括：
    - 文件数量和行数统计
    - 编程语言分布
    - 最大文件排行
    - 导出多种格式报告
    """
    click.echo(f"\n  🚀 CodePulse 代码统计可视化工具\n")
    click.echo(f"  分析目录: {os.path.abspath(dir)}\n")
    
    exclude_list = list(exclude) if exclude else []
    
    click.echo(f"  排除目录: {', '.join(exclude_list) if exclude_list else '无'}\n")
    click.echo("  正在分析...")
    
    stats = analyze_directory(dir, exclude_list)
    
    if format == 'terminal' or format is None:
        print_stats_table(stats)
        print_language_stats(stats)
        print_large_files(stats)
        
        chart = generate_ascii_chart(stats)
        if chart:
            print(chart)
        
        if output:
            if output.endswith('.json'):
                export_json(stats, output)
            elif output.endswith('.md'):
                export_markdown(stats, output)
    
    elif format == 'json':
        if output:
            export_json(stats, output)
        else:
            print(json.dumps(stats, ensure_ascii=False, indent=2))
    
    elif format == 'markdown':
        if output:
            export_markdown(stats, output)
        else:
            print("# 代码统计报告")
    
    click.echo(f"\n  ✨ 分析完成!\n")

if __name__ == '__main__':
    main()
