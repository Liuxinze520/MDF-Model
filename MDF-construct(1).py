from PIL import Image, ImageFilter, ImageEnhance
import numpy as np
import os

def enhance_tiff_clarity(image_path):
    """
    对TIFF图片进行清晰化处理（锐化+对比度提升），并保存为新文件
    
    参数:
        image_path (str): 原始TIFF图片的路径
    """
    try:
        # 打开TIFF图片，注意TIFF可能有多个通道/帧，这里读取第一帧（常见情况）
        with Image.open(image_path) as img:
            # 处理多帧TIFF的情况，取第一帧（如果是单帧，这一步不影响）
            img = img.convert("RGB")  # 转换为RGB模式，兼容多数处理场景
            
            # ========== 步骤1：锐化处理（增强细节边缘） ==========
            # 使用PIL的锐化滤镜（基础锐化）
            sharpened_img = img.filter(ImageFilter.SHARPEN)
            # 再使用自定义的高锐化核（进一步增强细节，可根据需求调整核参数）
            kernel = np.array([[-1, -1, -1],
                               [-1, 9, -1],
                               [-1, -1, -1]])  # 高通滤波核，突出中心像素
            # 将PIL图片转为numpy数组进行卷积运算
            img_array = np.array(sharpened_img)
            # 卷积处理（手动实现简单卷积，适配RGB三通道）
            height, width, channels = img_array.shape
            new_img_array = np.zeros_like(img_array)
            # 遍历像素（跳过边缘，避免越界）
            for i in range(1, height - 1):
                for j in range(1, width - 1):
                    for c in range(channels):
                        # 计算卷积值，取核内像素的加权和
                        patch = img_array[i-1:i+2, j-1:j+2, c]
                        new_pixel = np.sum(patch * kernel)
                        # 限制像素值在0-255之间（避免溢出）
                        new_img_array[i, j, c] = np.clip(new_pixel, 0, 255)
            # 转回PIL图片
            sharpened_img = Image.fromarray(new_img_array.astype(np.uint8))
            
            # ========== 步骤2：提升对比度（让画面层次更分明） ==========
            enhancer = ImageEnhance.Contrast(sharpened_img)
            enhanced_img = enhancer.enhance(1.5)  # 对比度提升1.5倍，可调整（1.0为原图）
            
            # ========== 步骤3：生成新文件名并保存 ==========
            # 分离文件路径、文件名和扩展名
            dir_name = os.path.dirname(image_path)
            file_name = os.path.basename(image_path)
            name, ext = os.path.splitext(file_name)
            # 生成新文件名：原命名-1.tiff
            new_file_name = f"{name}-1{ext}"
            new_image_path = os.path.join(dir_name, new_file_name)
            
            # 保存处理后的TIFF图片，保留高质量
            enhanced_img.save(new_image_path, format="TIFF", quality=100)
            
            print(f"图片清晰化处理完成！新文件路径：{new_image_path}")
    
    except FileNotFoundError:
        print(f"错误：找不到指定的图片文件 {image_path}")
    except PermissionError:
        print(f"错误：没有权限访问或写入文件 {image_path}")
    except Exception as e:
        print(f"处理图片时发生错误：{str(e)}")

# ************************* 配置参数 *************************
# 替换为你要处理的TIFF图片的完整路径（注意解决路径转义问题，这里用原始字符串r）
image_file_path = r"C:\Users\86135\Desktop\冯琳-毕业论文\1\图片10.tif" # 例如：r"C:\images\test.tiff"
# ***********************************************************

# 调用函数处理图片
enhance_tiff_clarity(image_file_path)