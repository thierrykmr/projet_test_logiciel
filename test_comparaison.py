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