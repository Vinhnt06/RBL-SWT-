import os

def estimate_tokens(text):
    """
    Estimates token count. Attempts to use tiktoken if installed,
    otherwise falls back to a word-based approximation (1 word ~ 1.3 tokens).
    """
    try:
        import tiktoken
        encoding = tiktoken.encoding_for_model("gpt-4o")
        return len(encoding.encode(text))
    except ImportError:
        # Fallback approximation
        words = text.split()
        return int(len(words) * 1.3) + 10

def generate_report():
    output_dir = "experiment/output_pipeline"
    if not os.path.exists(output_dir):
        print(f"Error: Output directory '{output_dir}' does not exist. Please run 'python3 experiment/run_pipeline.py' first.")
        return

    files = [f for f in os.listdir(output_dir) if f.endswith("_prompt.txt")]
    if not files:
        print(f"No prompt files found in '{output_dir}'.")
        return

    print("==================================================================")
    print("           BÁO CÁO THỰC TẾ TIÊU THỤ TOKEN & CHI PHÍ API           ")
    print("==================================================================")
    print(f"{'Tên file prompt':<55} | {'Ước tính Tokens':<15}")
    print("-" * 75)

    total_tokens = 0
    for file_name in sorted(files):
        file_path = os.path.join(output_dir, file_name)
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        tokens = estimate_tokens(content)
        total_tokens += tokens
        print(f"{file_name:<55} | {tokens:<15,}")

    # Cost calculation (GPT-4o standard pricing: $5.00 / 1M input tokens)
    input_cost = (total_tokens / 1000000) * 5.0
    # Output cost: assume average output is ~850 tokens per function
    estimated_output_tokens = len(files) * 850
    output_cost = (estimated_output_tokens / 1000000) * 15.0
    
    total_cost_usd = input_cost + output_cost
    total_cost_vnd = total_cost_usd * 25000

    print("-" * 75)
    print(f"{'TỔNG CỘNG INPUT TOKENS (Đã sinh):':<55} | {total_tokens:<15,}")
    print(f"{'Dự kiến Output Tokens (kỳ vọng):':<55} | {estimated_output_tokens:<15,}")
    print(f"{'Tổng Chi Phí Ước Tính (USD):':<55} | ${total_cost_usd:.4f}")
    print(f"{'Tổng Chi Phí Ước Tính (VNĐ):':<55} | {total_cost_vnd:,.0f} VNĐ")
    print("==================================================================")
    print("Ghi chú: Giá dựa trên GPT-4o ($5.00/1M Input, $15.00/1M Output tokens).")
    print("==================================================================")

if __name__ == "__main__":
    generate_report()
