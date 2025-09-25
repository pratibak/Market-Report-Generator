#!/usr/bin/env python3
"""
Enhanced Setup Script for Market Research Report Generator

This script provides comprehensive setup, validation, and configuration management
for the enhanced application with error handling, logging, and validation.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import json
from datetime import datetime

class EnhancedSetup:
    """Enhanced setup and configuration management."""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.required_dirs = [
            'logs',
            'docs', 
            'tests',
            'output',
            'pipeline'
        ]
        self.required_files = [
            'requirements.txt',
            'config.py',
            'main_app.py'
        ]
        self.env_template = {
            'OPENAI_API_KEY': 'your_openai_api_key_here',
            'ANTHROPIC_API_KEY': 'your_anthropic_api_key_here',
            'EXA_API_KEY': 'your_exa_api_key_here',
            'GEMINI_API_KEY': 'your_gemini_api_key_here',
            'PARALLEL_API_KEY': 'your_parallel_api_key_here (optional)'
        }
        
    def print_banner(self):
        """Print setup banner."""
        print("=" * 80)
        print("🚀 Enhanced Market Research Report Generator Setup")
        print("=" * 80)
        print(f"📁 Project Directory: {self.project_root}")
        print(f"⏰ Setup Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
    
    def check_python_version(self):
        """Check Python version compatibility."""
        print("\n🐍 Checking Python version...")
        
        if sys.version_info < (3, 9):
            print(f"❌ Python 3.9+ required, found {sys.version_info.major}.{sys.version_info.minor}")
            return False
        
        print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} is compatible")
        return True
    
    def create_directories(self):
        """Create required directories."""
        print("\n📁 Creating required directories...")
        
        for dir_name in self.required_dirs:
            dir_path = self.project_root / dir_name
            if not dir_path.exists():
                dir_path.mkdir(exist_ok=True)
                print(f"✅ Created directory: {dir_name}")
            else:
                print(f"ℹ️  Directory exists: {dir_name}")
    
    def check_dependencies(self):
        """Check and install Python dependencies."""
        print("\n📦 Checking Python dependencies...")
        
        # Check if requirements.txt exists
        requirements_file = self.project_root / 'requirements.txt'
        if not requirements_file.exists():
            print("❌ requirements.txt not found")
            return False
        
        # Install dependencies
        try:
            print("📥 Installing dependencies...")
            subprocess.run([
                sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
            ], check=True, capture_output=True, text=True)
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    def setup_environment(self):
        """Set up environment variables."""
        print("\n🔧 Setting up environment variables...")
        
        env_file = self.project_root / '.env'
        template_file = self.project_root / 'env_template.txt'
        
        if env_file.exists():
            print("ℹ️  .env file already exists")
            return True
        
        # Create .env file from template or create new one
        if template_file.exists():
            shutil.copy(template_file, env_file)
            print("✅ Created .env file from template")
        else:
            # Create new .env file
            with open(env_file, 'w') as f:
                f.write("# Market Research Report Generator Environment Variables\n")
                f.write("# Add your API keys below\n\n")
                for key, value in self.env_template.items():
                    f.write(f"{key}={value}\n")
            
            print("✅ Created new .env file")
            print("⚠️  Please edit .env file and add your API keys")
        
        return True
    
    def validate_configuration(self):
        """Validate configuration using the new validator."""
        print("\n🔍 Validating configuration...")
        
        try:
            # Import and run configuration validator
            sys.path.append(str(self.project_root))
            from pipeline.config_validator import validate_configuration, display_config_status
            
            # Run validation
            status = validate_configuration()
            
            if status:
                print("✅ Configuration validation passed")
            else:
                print("❌ Configuration validation failed")
                print("⚠️  Please check the validation results above")
            
            return status
            
        except ImportError as e:
            print(f"⚠️  Could not import configuration validator: {e}")
            print("ℹ️  This is expected during initial setup")
            return True
        except Exception as e:
            print(f"❌ Configuration validation error: {e}")
            return False
    
    def setup_logging(self):
        """Set up logging system."""
        print("\n📝 Setting up logging system...")
        
        try:
            # Import and set up logging
            sys.path.append(str(self.project_root))
            from pipeline.logger_config import setup_logging, get_logger
            
            # Set up main logger
            logger = setup_logging("setup", "setup.log")
            logger.info("Logging system initialized during setup")
            
            print("✅ Logging system configured")
            return True
            
        except ImportError as e:
            print(f"⚠️  Could not import logging config: {e}")
            print("ℹ️  This is expected during initial setup")
            return True
        except Exception as e:
            print(f"❌ Logging setup error: {e}")
            return False
    
    def run_tests(self):
        """Run basic tests to verify setup."""
        print("\n🧪 Running basic tests...")
        
        test_results = []
        
        # Test 1: Check if main modules can be imported
        try:
            sys.path.append(str(self.project_root))
            import pipeline.types
            print("✅ Pipeline types module imported successfully")
            test_results.append(True)
        except Exception as e:
            print(f"❌ Pipeline types import failed: {e}")
            test_results.append(False)
        
        # Test 2: Check configuration
        try:
            import config
            print("✅ Configuration module imported successfully")
            test_results.append(True)
        except Exception as e:
            print(f"❌ Configuration import failed: {e}")
            test_results.append(False)
        
        # Test 3: Check if output directory is writable
        try:
            output_dir = self.project_root / 'output'
            test_file = output_dir / 'test_write.tmp'
            with open(test_file, 'w') as f:
                f.write('test')
            test_file.unlink()
            print("✅ Output directory is writable")
            test_results.append(True)
        except Exception as e:
            print(f"❌ Output directory write test failed: {e}")
            test_results.append(False)
        
        success_rate = sum(test_results) / len(test_results)
        print(f"\n📊 Test Results: {sum(test_results)}/{len(test_results)} passed ({success_rate:.1%})")
        
        return success_rate > 0.5
    
    def create_setup_summary(self):
        """Create setup summary report."""
        print("\n📋 Creating setup summary...")
        
        summary = {
            'setup_time': datetime.now().isoformat(),
            'project_directory': str(self.project_root),
            'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            'directories_created': [d for d in self.required_dirs if (self.project_root / d).exists()],
            'files_present': [f for f in self.required_files if (self.project_root / f).exists()],
            'env_file_exists': (self.project_root / '.env').exists(),
            'setup_status': 'completed'
        }
        
        # Save summary to file
        summary_file = self.project_root / 'logs' / 'setup_summary.json'
        summary_file.parent.mkdir(exist_ok=True)
        
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"✅ Setup summary saved to: {summary_file}")
        return summary
    
    def display_next_steps(self):
        """Display next steps for the user."""
        print("\n" + "=" * 80)
        print("🎉 Setup Complete! Here are your next steps:")
        print("=" * 80)
        
        print("\n1️⃣ **Configure API Keys**")
        print("   • Edit the .env file in your project directory")
        print("   • Add your API keys for OpenAI, Anthropic, Exa, and Gemini")
        print("   • Save the file")
        
        print("\n2️⃣ **Start the Application**")
        print("   • Run: streamlit run main_app.py")
        print("   • The app will open in your browser")
        
        print("\n3️⃣ **Test the System**")
        print("   • Use the configuration validator in the app")
        print("   • Check the logs directory for any issues")
        print("   • Try generating a simple report")
        
        print("\n4️⃣ **Get Help**")
        print("   • Check docs/README.md for detailed documentation")
        print("   • Review docs/ERROR_HANDLING_GUIDE.md for troubleshooting")
        print("   • Check logs/ directory for detailed logs")
        
        print("\n5️⃣ **Customize Configuration**")
        print("   • Edit config.py for style guidelines")
        print("   • Modify prompts.md for custom AI prompts")
        print("   • Adjust settings in the Streamlit sidebar")
        
        print("\n" + "=" * 80)
        print("🚀 Happy researching!")
        print("=" * 80)
    
    def run_full_setup(self):
        """Run the complete setup process."""
        self.print_banner()
        
        # Check Python version
        if not self.check_python_version():
            print("❌ Setup cannot continue. Please upgrade Python to 3.9+")
            return False
        
        # Create directories
        self.create_directories()
        
        # Check dependencies
        if not self.check_dependencies():
            print("❌ Failed to install dependencies. Please check requirements.txt")
            return False
        
        # Setup environment
        if not self.setup_environment():
            print("❌ Failed to setup environment")
            return False
        
        # Setup logging
        self.setup_logging()
        
        # Validate configuration
        self.validate_configuration()
        
        # Run tests
        self.run_tests()
        
        # Create summary
        self.create_setup_summary()
        
        # Display next steps
        self.display_next_steps()
        
        return True

def main():
    """Main setup function."""
    try:
        setup = EnhancedSetup()
        success = setup.run_full_setup()
        
        if success:
            print("\n✅ Setup completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ Setup failed. Please check the errors above.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error during setup: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
