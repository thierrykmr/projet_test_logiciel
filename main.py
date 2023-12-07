import os
from PIL import Image
import matplotlib.pyplot as plt
from matplotlib import colors
import random

def generate_random_colors(n):
    # Generate n random colors in hexadecimal format
    random_hex_colors = ['#' + ''.join(random.choices('0123456789ABCDEF', k=6)) for _ in range(n)]

    # Convert hexadecimal colors to RGB format
    random_rgb_colors = [colors.hex2color(color) for color in random_hex_colors]

    return random_rgb_colors

def calculate_file_types(directory):
    python_size = 0
    image_size = 0
    other_size = 0

    for root, dirs, files in os.walk(directory):
        for file in files:
            file_path = os.path.join(root, file)
            file_size = os.path.getsize(file_path)

            if file.endswith(".py"):
                python_size += file_size
            elif is_image(file_path):
                image_size += file_size
            else:
                other_size += file_size

    return python_size, image_size, other_size

def is_image(file_path):
    try:
        Image.open(file_path)
        return True
    except (IOError, OSError):
        return False

def plot_combined_stats(directories):
    num_directories = len(directories)
    random_colors = generate_random_colors(num_directories)
    
    fig, axes = plt.subplots(num_directories, 1, figsize=(8, 6 * num_directories))
    categories = ['Python Files', 'Images', 'Other Files']
    l_size = l_python_size, l_image_size, l_other_size = [], [], []
    for dir in directories:
        python_size, image_size, other_size = calculate_file_types(dir)
        l_python_size.append(python_size)
        l_image_size.append(image_size)
        l_other_size.append(other_size)
    
    for i in range(3):
        axes[i].bar(directories, l_size[i], color=random_colors)
        axes[i].set_xlabel('File Types')
        axes[i].set_ylabel('Space (bytes)')
        axes[i].set_title(f'Space Distribution for {categories[i]}')        

        # Add text annotations with exact values on the y-axis
        for j, value in enumerate(l_size[i]):
            axes[i].text(j, value, f'{value} B', ha='center', va='bottom')


    plt.tight_layout(pad=5.0)
    plt.show()

################################################################""
import os
import ast
from radon.raw import analyze
from radon.complexity import cc_visit, cc_rank
from radon.metrics import mi_visit, mi_rank, h_visit_ast

def describe_cc_rank(score):
    if score == 'A':
        return 'A (low risk - simple block)'
    elif score == 'B':
        return 'B (low risk - well-structured and stable block)'
    elif score == 'C':
        return 'C (moderate risk - slightly complex block)'
    elif score == 'D':
        return 'D (more than moderate risk - more complex block)'
    elif score == 'E':
        return 'E (high risk - complex block, alarming)'
    elif score == 'F':
        return 'F (very high risk - error-prone, unstable block)'
    else:
        return 'Unknown'

def describe_mi_rank(score):
    if score == 'A':
        return 'A (high maintainability)'
    elif score == 'B':
        return 'B (moderate maintainability)'
    elif score == 'C':
        return 'C (low maintainability)'
    else:
        return 'Unknown'

def calculate_complexity(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
        try:
            raw_result = analyze(content)
            cc_result = cc_visit(content)
            mi_result = mi_visit(content, multi=True)

            # Add Halstead metrics
            ast_node = ast.parse(content)
            halstead_result = h_visit_ast(ast_node)

            # Extract metrics for each function
            function_metrics = {}
            for function in halstead_result.functions:
                function_name = function[0]
                function_report = function[1]
                function_metrics[function_name] = {
                    'h1': function_report.h1,
                    'h2': function_report.h2,
                    'N1': function_report.N1,
                    'N2': function_report.N2,
                    'h': function_report.vocabulary,
                    'N': function_report.length,
                    'calculated_length': function_report.calculated_length,
                    'volume': function_report.volume,
                    'difficulty': function_report.difficulty,
                    'effort': function_report.effort,
                    'time': function_report.time,
                    'bugs': function_report.bugs,
                }

            # Aggregate metrics for the entire file
            file_complexity = {
                'file': file_path,
                'loc': raw_result.loc,
                'lloc': raw_result.lloc,
                'sloc': raw_result.sloc,
                'comments': raw_result.comments,
                'complexity': sum(entry.complexity for entry in cc_result),
                'cc_rank': cc_rank(sum(entry.complexity for entry in cc_result)),
                'cc_description': describe_cc_rank(cc_rank(sum(entry.complexity for entry in cc_result))),
                'mi': mi_result,
                'mi_rank': mi_rank(mi_result),
                'mi_description': describe_mi_rank(mi_rank(mi_result)),
                'function_metrics': function_metrics,
                'halstead_metrics': {
                    'h1': halstead_result.total.h1,
                    'h2': halstead_result.total.h2,
                    'N1': halstead_result.total.N1,
                    'N2': halstead_result.total.N2,
                    'h': halstead_result.total.vocabulary,
                    'N': halstead_result.total.length,
                    'calculated_length': halstead_result.total.calculated_length,
                    'volume': halstead_result.total.volume,
                    'difficulty': halstead_result.total.difficulty,
                    'effort': halstead_result.total.effort,
                    'time': halstead_result.total.time,
                    'bugs': halstead_result.total.bugs,
                },
            }
            return file_complexity
        except Exception as e:
            print(f"Error analyzing complexity for {file_path}: {e}")
            return None

def print_complexities(directories):
    for directory in directories:
        all_complexities = []
        print(f"Project name:{directory}")
        print(f"{'File':<30} {'Loc':<5} {'Lloc':<5} {'Sloc':<5} {'Comments':<8} {'Complexity':<10} {'MI':<10}")
        print("=" * 200)
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.endswith(".py"):
                    file_path = os.path.join(root, file)
                    complexity = calculate_complexity(file_path)
                    if complexity is not None:
                        all_complexities.append(complexity)
                        print(f"{file_path:<30} {complexity['loc']:<5} {complexity['lloc']:<5} {complexity['sloc']:<5} {complexity['comments']:<8} {complexity['complexity']:<10} {complexity['mi']:<10}")
                        print("CC Rank : ", complexity['cc_description'])
                        print("MI Rank : ", complexity['mi_description'])
                        
                        print("\nHalstead Metrics:")
                        for param_name, param_value in complexity['halstead_metrics'].items():
                            print(f"  {param_name:<20}: {param_value}")
                        print("=" * 200)
###########################################################

if __name__ == "__main__":
    # List of directories and corresponding titles
    directories = ["pong-python", "snake-pygame", "Tic-Tac-Toe"]
    plot_combined_stats(directories)
    print_complexities(directories)





    
    
