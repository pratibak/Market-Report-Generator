#!/usr/bin/env python3
"""
Environment Setup Helper Script
This script helps users set up their environment for the Market Research Report Generator.
"""

import os
import sys
from pathlib import Path

def check_env_file():
    """Check if .env file exists and has required API keys"""
    env_path = Path('.env')
    
    if not env_path.exists():
        print("❌ No .env file found!")
        print("\n📝 To create one:")
        print("1. Copy env_template.txt to .env")
        print("2. Fill in your API keys")
        print("3. Save the file")
        return False
    
    # Read .env file
    with open(env_path, 'r') as f:
        content = f.read()
    
    # Check for required API keys
    required_keys = [
        'OPENAI_API_KEY',
        'ANTHROPIC_API_KEY', 
        'EXA_API_KEY',
        'GEMINI_API_KEY',
        'PARALLEL_API_KEY'
    ]
    
    missing_keys = []
    for key in required_keys:
        if f'{key}=' not in content or f'{key}=your_' in content:
            missing_keys.append(key)
    
    if missing_keys:
        print(f"⚠️  Missing or placeholder API keys: {', '.join(missing_keys)}")
        print("Please update your .env file with actual API keys.")
        return False
    
    print("✅ .env file found with all required API keys")
    return True

def create_env_file():
    """Create .env file from template"""
    template_path = Path('env_template.txt')
    env_path = Path('.env')
    
    if not template_path.exists():
        print("❌ env_template.txt not found!")
        return False
    
    if env_path.exists():
        response = input("⚠️  .env file already exists. Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Skipping .env file creation.")
            return True
    
    # Copy template to .env
    with open(template_path, 'r') as f:
        template_content = f.read()
    
    with open(env_path, 'w') as f:
        f.write(template_content)
    
    print("✅ Created .env file from template")
    print("📝 Please edit .env and add your actual API keys")
    return True

def main():
    print("🔧 Market Research Report Generator - Environment Setup")
    print("=" * 60)
    
    # Check current environment
    print("\n🔍 Checking current environment...")
    env_ok = check_env_file()
    
    if not env_ok:
        print("\n🛠️  Setting up environment...")
        if create_env_file():
            print("\n📋 Next steps:")
            print("1. Edit .env file and add your API keys")
            print("2. Get API keys from:")
            print("   - OpenAI: https://platform.openai.com/api-keys")
            print("   - Anthropic: https://console.anthropic.com/")
            print("   - Exa: https://exa.ai/")
            print("   - Google Gemini: https://makersuite.google.com/app/apikey")
            print("   - Parallel AI: https://parallelai.xyz/")
            print("3. Run the application: streamlit run main_app.py")
        else:
            print("❌ Failed to create .env file")
            sys.exit(1)
    else:
        print("\n✅ Environment is properly configured!")
        print("🚀 You can now run: streamlit run main_app.py")

if __name__ == "__main__":
    main()
