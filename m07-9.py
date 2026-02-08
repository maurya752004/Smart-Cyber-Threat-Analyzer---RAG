#!/usr/bin/env python3
"""
Smart Cyber Threat Analyzer - Quick Launch Menu
All-in-one command interface for threat analysis
Just run: python m07-9.py
"""

import sys
import os
from pathlib import Path


def show_banner():
    """Display welcome banner"""
    print("\n" + "=" * 80)
    print("🚀 SMART CYBER THREAT ANALYZER - Quick Launch")
    print("=" * 80)
    print("\n📋 SELECT AN OPTION:\n")
    print("  [1] 🔄 Interactive Analysis (Multi-query, save reports)")
    print("  [2] ❓ Single Query (Ask one question)")
    print("  [3] 📄 Save Report (Analyze & export to file)")
    print("  [4] 🧪 Run Tests (Verify system)")
    print("\n" + "-" * 80 + "\n")


def option_1_interactive():
    """Option 1: Interactive Analysis Mode"""
    print("\n🔄 INTERACTIVE ANALYSIS MODE")
    print("=" * 80)
    print("Enter threat questions. Save reports after each analysis.")
    print("Type 'quit' or 'exit' to end.\n")
    
    os.system("python3 threat_intelligence.py --interactive")


def option_2_single_query():
    """Option 2: Single Query"""
    print("\n❓ SINGLE QUERY MODE")
    print("=" * 80)
    print("Enter your threat question (or type 'skip' to go back):\n")
    
    query = input("🔍 Your question: ").strip()
    
    if query.lower() == 'skip':
        print("Skipping...")
        return
    
    if not query:
        print("❌ No query provided")
        return
    
    print("\n⏳ Analyzing threat...")
    os.system(f'python3 threat_intelligence.py "{query}"')


def option_3_save_report():
    """Option 3: Save Report"""
    print("\n📄 SAVE REPORT MODE")
    print("=" * 80)
    print("Generate analysis and save to file.\n")
    
    query = input("🔍 Threat question: ").strip()
    if not query:
        print("❌ No query provided")
        return
    
    filename = input("📁 Output filename (default: threat_report.txt): ").strip()
    if not filename:
        filename = "threat_report.txt"
    
    if not filename.endswith('.txt'):
        filename += '.txt'
    
    print(f"\n⏳ Generating and saving to {filename}...")
    os.system(f'python3 threat_intelligence.py "{query}" -o {filename}')
    
    if Path(filename).exists():
        size = Path(filename).stat().st_size / 1024
        print(f"\n✅ Report saved: {filename} ({size:.1f} KB)")


def option_4_run_tests():
    """Option 4: Run Tests"""
    print("\n🧪 TEST MODE")
    print("=" * 80)
    print("Running comprehensive system tests...\n")
    
    os.system("python3 test_day4_system.py")


def show_quick_start():
    """Show quick reference"""
    print("\n" + "=" * 80)
    print("⚡ QUICK START GUIDE")
    print("=" * 80)
    print("""
📚 DOCUMENTATION:
  • README.md - Full project overview
  • DAY3_EMBEDDINGS_FAISS.md - Search details
  • DAY4_RAG_INTELLIGENCE.md - RAG details
  • SUBMISSION.md - Deployment guide

🔧 COMMAND LINE (Direct Use):
  python threat_intelligence.py --interactive
  python threat_intelligence.py "Your question"
  python threat_intelligence.py "Query" -o report.txt
  python test_day4_system.py

📊 DATA:
  • 84,193 threat records indexed
  • 15 threat types covered
  • 100% offline operation

🎯 FEATURES:
  ✅ Semantic threat search (FAISS)
  ✅ AI-powered analysis (GPT-2 RAG)
  ✅ Professional reports
  ✅ Interactive mode
  ✅ Batch processing
  ✅ CPU optimized (no GPU)
""")
    print("=" * 80 + "\n")


def main():
    """Main menu loop"""
    show_banner()
    
    while True:
        try:
            choice = input("👉 Enter option (1-4) or 'q' to quit: ").strip().lower()
            
            if choice == 'q' or choice == 'quit':
                print("\n👋 Thank you! Goodbye!\n")
                break
            
            if choice == 'help':
                show_quick_start()
                continue
            
            if choice == '1':
                option_1_interactive()
            elif choice == '2':
                option_2_single_query()
            elif choice == '3':
                option_3_save_report()
            elif choice == '4':
                option_4_run_tests()
            else:
                print("❌ Invalid option. Please enter 1, 2, 3, 4, or 'q' to quit.\n")
                continue
            
            # Return to menu
            print("\n" + "-" * 80)
            show_banner()
            
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 Session ended. Goodbye!\n")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            continue


if __name__ == '__main__':
    main()
