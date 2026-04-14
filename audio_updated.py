import json
import asyncio
import edge_tts
import os
from pathlib import Path

# 配置
JSON_FILE = 'illustration_software_vocab_120.json'  # 确认文件名正确
OUTPUT_DIR = 'software_audio_assets'
VOICE = "en-US-AndrewNeural"
CONCURRENCY_LIMIT = 5  # 限制同时进行的请求数量，避免被封或超时
RETRIES = 3            # 失败后重试次数

# 信号量，用于控制并发
semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)

async def generate_audio_with_retry(text, filename, label):
    """带重试机制的音频生成"""
    if not text or str(text).strip() == "":
        print(f"跳过空文本: {label}")
        return

    async with semaphore:  # 控制并发数
        for attempt in range(RETRIES):
            try:
                communicate = edge_tts.Communicate(text, VOICE)
                await communicate.save(filename)
                return  # 成功则退出
            except Exception as e:
                if attempt < RETRIES - 1:
                    wait_time = 2 * (attempt + 1)
                    print(f"请求失败 ({label})，{wait_time}秒后进行第 {attempt + 2} 次尝试... 错误: {e}")
                    await asyncio.sleep(wait_time)
                else:
                    print(f"多次尝试后仍然失败 ({label}): {filename}")

async def main():
    word_dir = Path(OUTPUT_DIR) / "words"
    example_dir = Path(OUTPUT_DIR) / "examples"
    word_dir.mkdir(parents=True, exist_ok=True)
    example_dir.mkdir(parents=True, exist_ok=True)

    with open(JSON_FILE, 'r', encoding='utf-8') as f:
        vocab_list = json.load(f)

    total = len(vocab_list)
    print(f"开始处理 {total} 个词汇，限流并发数为 {CONCURRENCY_LIMIT}...")

    tasks = []
    for item in vocab_list:
        word = item['word']
        example = item.get('example_en', "")
        
        safe_word = "".join([c for c in word if c.isalnum() or c in (' ', '-', '_')]).strip()
        
        word_file = word_dir / f"{safe_word}.mp3"
        example_file = example_dir / f"{safe_word}_ex.mp3"

        # 检查是否已存在，避免重复下载
        if not word_file.exists():
            tasks.append(generate_audio_with_retry(word, str(word_file), f"单词: {word}"))
        
        if not example_file.exists():
            tasks.append(generate_audio_with_retry(example, str(example_file), f"例句: {word}"))

    # 执行所有任务
    await asyncio.gather(*tasks)
    print(f"\n处理完成！音频保存在: {os.path.abspath(OUTPUT_DIR)}")

if __name__ == "__main__":
    asyncio.run(main())