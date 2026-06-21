import os
import sys
import json
import lizard

def analyze_complexity(file_path):
    """
    Analyzes the file and returns functions with cyclomatic complexity between 5 and 15.
    """
    results = []
    try:
        # Run lizard analysis
        analysis = lizard.analyze_file(file_path)
        for func in analysis.function_list:
            cc = func.cyclomatic_complexity
            if 5 <= cc <= 15:
                results.append({
                    "filename": os.path.basename(file_path),
                    "filepath": file_path,
                    "function_name": func.name,
                    "start_line": func.start_line,
                    "end_line": func.end_line,
                    "complexity": cc,
                    "nloc": func.nloc,
                    "parameters": func.parameter_count
                })
    except Exception as e:
        print(f"Error analyzing {file_path}: {e}")
    return results

def generate_prompt(filepath, func_name, start_line, end_line, language):
    """
    Generates a zero-shot prompt for GPT-4o to write unit tests for the selected function.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Extract the code of the function
        func_code = "".join(lines[start_line-1:end_line])
        
        prompt = f"""You are an expert in software testing. Write a comprehensive unit test suite for the following {language} function.
Ensure that:
1. The test suite compiles and runs successfully.
2. It targets maximum branch coverage.
3. It includes robust assertions to identify logical defects.

Source Function:
```{language.lower()}
{func_code}
```

Write only the complete, executable test code block. Do not include markdown explanations outside the code block.
"""
        return prompt
    except Exception as e:
        return f"Error generating prompt: {e}"

def main():
    # Directories
    input_dir = "experiment/input_code"
    output_dir = "experiment/output_pipeline"
    
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    
    # Check if input directory is empty
    files = [os.path.join(root, name)
             for root, dirs, files in os.walk(input_dir)
             for name in files
             if name.endswith(('.java', '.py'))]
             
    if not files:
        # Create a dummy python file for testing the pipeline if empty
        dummy_file = os.path.join(input_dir, "sample_code.py")
        with open(dummy_file, 'w', encoding='utf-8') as f:
            f.write("""def process_user_data(data):
    # This function has CC = 5 (medium complexity)
    result = {}
    if not data:
        return result
    
    if "age" in data:
        if data["age"] < 18:
            result["status"] = "minor"
        else:
            result["status"] = "adult"
    else:
        result["status"] = "unknown"
        
    if "verified" in data and data["verified"]:
        result["verified"] = True
    else:
        result["verified"] = False
        
    return result
""")
        files = [dummy_file]
        print(f"Created dummy sample file at {dummy_file} to demonstrate the pipeline.")

    all_filtered_functions = []
    
    print("\n--- STAGE 1: Static Analysis & CC Filtering (GAP-D) ---")
    for file_path in files:
        ext = os.path.splitext(file_path)[1]
        lang = "Java" if ext == ".java" else "Python"
        print(f"Analyzing {file_path} ({lang})...")
        funcs = analyze_complexity(file_path)
        for f in funcs:
            f["language"] = lang
            all_filtered_functions.append(f)
            print(f" -> Found functon '{f['function_name']}' with CC = {f['complexity']} (Matched CC 5-15)")

    print(f"\n--- STAGE 2: Prompt Generation ---")
    prompts_saved = []
    for idx, func in enumerate(all_filtered_functions):
        prompt = generate_prompt(
            func["filepath"],
            func["function_name"],
            func["start_line"],
            func["end_line"],
            func["language"]
        )
        
        # Save prompt to output directory
        safe_func_name = func['function_name'].replace(':', '_')
        out_filename = f"{func['language'].lower()}_{safe_func_name}_prompt.txt"
        out_path = os.path.join(output_dir, out_filename)
        with open(out_path, 'w', encoding='utf-8') as out_f:
            out_f.write(prompt)
        
        print(f"Saved prompt for '{func['function_name']}' to: {out_path}")
        prompts_saved.append((func, prompt, out_filename))
        
    print(f"\nSummary: Filtered {len(all_filtered_functions)} functions and generated {len(prompts_saved)} prompts successfully.")

    # --- STAGE 3: LLM Test Generation (Optional - triggers if API key is present) ---
    print("\n--- STAGE 3: LLM Test Generation (GPT-4o) ---")
    
    # Try to load .env file manually first, and fallback to dotenv
    if os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    parts = line.split("=", 1)
                    os.environ[parts[0].strip()] = parts[1].strip()
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    api_key = os.environ.get("OPENAI_API_KEY")
    
    # Auto-detect local Ollama as a free/offline alternative
    use_ollama = False
    ollama_model = "qwen2.5-coder" # default coder model, can fallback to llama3 or codellama
    import urllib.request
    try:
        req = urllib.request.Request("http://localhost:11434/api/tags")
        with urllib.request.urlopen(req, timeout=1) as response:
            if response.status == 200:
                use_ollama = True
                # Try to extract the first available model name
                tags = json.loads(response.read().decode("utf-8"))
                if tags.get("models"):
                    ollama_model = tags["models"][0]["name"]
                print(f"[INFO] Phát hiện Ollama đang chạy cục bộ. Sử dụng mô hình: {ollama_model}")
    except Exception:
        pass

    if not api_key and not use_ollama:
        print("[INFO] Bỏ qua Stage 3 vì chưa cấu hình LLM.")
        print("[HD 1 - Miễn phí]: Cài đặt Ollama (https://ollama.com) trên máy Mac, chạy lệnh 'ollama run qwen2.5-coder' rồi chạy lại script này để sinh code offline miễn phí.")
        print("[HD 2 - OpenAI]: Điền OPENAI_API_KEY vào file '.env' ở thư mục gốc.")
        return

    print("Bắt đầu gọi LLM để sinh test case thực tế...")
    test_out_dir = os.path.join(output_dir, "generated_tests")
    os.makedirs(test_out_dir, exist_ok=True)

    for func, prompt, prompt_filename in prompts_saved:
        print(f"Đang gửi request cho hàm '{func['function_name']}' ({func['language']})...")
        
        if use_ollama:
            url = "http://localhost:11434/v1/chat/completions"
            headers = {"Content-Type": "application/json"}
            data = {
                "model": ollama_model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2
            }
        else:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
            data = {
                "model": "gpt-4o",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2
            }
        
        try:
            req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers=headers)
            with urllib.request.urlopen(req) as response:
                res_data = json.loads(response.read().decode("utf-8"))
                test_code = res_data["choices"][0]["message"]["content"]
                
                # Extract code block if LLM returned markdown code blocks
                if "```" in test_code:
                    lines = test_code.split("\n")
                    code_lines = []
                    inside_block = False
                    for line in lines:
                        if line.strip().startswith("```"):
                            inside_block = not inside_block
                            continue
                        if inside_block:
                            code_lines.append(line)
                    test_code = "\n".join(code_lines)
                
                ext = ".java" if func["language"] == "Java" else ".py"
                safe_func_name = func['function_name'].replace(':', '_')
                test_filename = f"test_{safe_func_name}{ext}"
                test_path = os.path.join(test_out_dir, test_filename)
                
                with open(test_path, 'w', encoding='utf-8') as test_f:
                    test_f.write(test_code)
                
                print(f" -> [THÀNH CÔNG] Đã lưu test case thực tế tại: {test_path}")
                
        except Exception as e:
            print(f" -> [LỖI API] Không thể gọi GPT-4o cho hàm {func['function_name']}: {e}")

if __name__ == "__main__":
    main()
