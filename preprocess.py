import os
from PIL import Image

# ================= 配置区域 =================
# 原始图片文件夹路径
INPUT_FOLDER = "raw_images"
# 处理后输出文件夹路径
OUTPUT_FOLDER = "train_data"
# 目标尺寸 (文档要求 512x512)
TARGET_SIZE = (512, 512)
# 统一的触发词 (文档建议: 空 prompt 或绝对稳定描述)
TRIGGER_WORD = "ACNH style, animal crossing, 1boy" 
# 注意：如果是女性角色多，可以写 1girl，或者干脆只写 "ACNH style"
# ===========================================

def process_images():
    # 1. 确保输出目录存在
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
        print(f"✅ 已创建输出目录: {OUTPUT_FOLDER}")

    # 2. 获取所有图片文件
    supported_extensions = ('.jpg', '.jpeg', '.png', '.webp', '.bmp')
    files = [f for f in os.listdir(INPUT_FOLDER) if f.lower().endswith(supported_extensions)]
    
    print(f"🔍 找到 {len(files)} 张图片，开始处理...")
    
    count = 0
    for filename in files:
        try:
            img_path = os.path.join(INPUT_FOLDER, filename)
            
            with Image.open(img_path) as img:
                # --- 步骤 A: 转换颜色模式 ---
                # 防止 PNG 透明通道导致报错，统一转为 RGB
                if img.mode != "RGB":
                    img = img.convert("RGB")

                # --- 步骤 B: 智能居中裁剪 (Center Crop) ---
                # 逻辑：找出短边，以短边为基准切出一个正方形
                width, height = img.size
                short_edge = min(width, height)
                
                # 计算裁剪区域 (左, 上, 右, 下)
                left = (width - short_edge) / 2
                top = (height - short_edge) / 2
                right = (width + short_edge) / 2
                bottom = (height + short_edge) / 2
                
                # 执行裁剪
                img_cropped = img.crop((left, top, right, bottom))
                
                # --- 步骤 C: 缩放 (Resize) ---
                # 高质量缩放到 512x512
                img_resized = img_cropped.resize(TARGET_SIZE, Image.Resampling.LANCZOS)
                
                # --- 步骤 D: 保存图片 ---
                # 统一保存为 jpg，质量 95
                base_name = os.path.splitext(filename)[0]
                new_filename = f"{base_name}.jpg"
                save_path = os.path.join(OUTPUT_FOLDER, new_filename)
                img_resized.save(save_path, quality=95)
                
                # --- 步骤 E: 自动生成标签文件 (.txt) ---
                # 文档要求：图片和 txt 同名
                txt_filename = f"{base_name}.txt"
                txt_path = os.path.join(OUTPUT_FOLDER, txt_filename)
                
                with open(txt_path, "w", encoding="utf-8") as f:
                    f.write(TRIGGER_WORD)

                count += 1
                if count % 10 == 0:
                    print(f"⚡ 已处理 {count} 张...")

        except Exception as e:
            print(f"❌ 处理图片 {filename} 失败: {e}")

    print(f"\n🎉 处理完成！共生成 {count} 对训练数据。")
    print(f"📂 请前往 '{OUTPUT_FOLDER}' 文件夹查看结果。")

if __name__ == "__main__":
    process_images()