import json
import asyncio
import edge_tts
import os
from pathlib import Path

# 配置路径
JSON_FILE = 'illustration_software_vocab_120.json'
OUTPUT_DIR = 'software_audio_assets'
# 建议声音：en-US-AvaNeural (女), en-US-AndrewNeural (男), en-GB-SoniaNeural (英音女)
VOICE = "en-US-AndrewNeural" 

async def generate_audio(text, filename):
    """调用 Edge TTS 生成音频文件"""
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(filename)

async def main():
    # 创建输出目录
    word_dir = Path(OUTPUT_DIR) / "words"
    example_dir = Path(OUTPUT_DIR) / "examples"
    word_dir.mkdir(parents=True, exist_ok=True)
    example_dir.mkdir(parents=True, exist_ok=True)

    # 读取词库
    with open(JSON_FILE, 'r', encoding='utf-8') as f:
        vocab_list = json.load(f)

    total = len(vocab_list)
    print(f"开始处理 {total} 个词汇...")

    for i, item in enumerate(vocab_list):
        word = item['word']
        example = item['example_en']
        
        # 处理文件名（去除特殊字符）
        safe_word = "".join([c for c in word if c.isalnum() or c in (' ', '-', '_')]).strip()
        
        word_file = word_dir / f"{safe_word}.mp3"
        example_file = example_dir / f"{safe_word}_ex.mp3"

        # 生成单词音频
        print(f"[{i+1}/{total}] 正在生成: {word}")
        tasks = [
            generate_audio(word, str(word_file)),
            generate_audio(example, str(example_file))
        ]
        
        # 异步运行单词和例句生成
        await asyncio.gather(*tasks)
        
        # 适当缓冲，避免请求过快（虽然 Edge TTS 限制较松）
        if i % 10 == 0:
            await asyncio.sleep(0.5)

    print(f"\n全部完成！音频文件保存在: {os.path.abspath(OUTPUT_DIR)}")

if __name__ == "__main__":
    asyncio.run(main())