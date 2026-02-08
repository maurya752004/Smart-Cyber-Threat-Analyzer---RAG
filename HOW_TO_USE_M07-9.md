# 🚀 How to Use M07-9 - Quick Launch Guide

## 📌 What is M07-9?

**M07-9** is a single command that gives you 4 different ways to analyze cyber threats:
1. **Interactive Mode** - Ask multiple questions
2. **Single Query** - Ask one question
3. **Save Report** - Save analysis to a file
4. **Run Tests** - Check if everything works

---

## ✅ STEP 1: Start the Program

Simply open terminal and run:

```bash
python3 m07-9.py
```

You will see:

```
================================================================================
🚀 SMART CYBER THREAT ANALYZER - Quick Launch
================================================================================

📋 SELECT AN OPTION:

  [1] 🔄 Interactive Analysis (Multi-query, save reports)
  [2] ❓ Single Query (Ask one question)
  [3] 📄 Save Report (Analyze & export to file)
  [4] 🧪 Run Tests (Verify system)

--------------------------------------------------------------------------------

👉 Enter option (1-4) or 'q' to quit: 
```

---

## 📖 EXAMPLE 1: Interactive Analysis (Option 1)

### Step-by-Step:

**Step 1:** When you see the menu, type `1` and press Enter

```
👉 Enter option (1-4) or 'q' to quit: 1
```

**Step 2:** You will see:

```
🔄 INTERACTIVE ANALYSIS MODE
================================================================================
Enter threat questions. Save reports after each analysis.
Type 'quit' or 'exit' to end.

Ask a threat question, press Enter:
```

**Step 3:** Type your question about a threat:

```
Ask a threat question, press Enter: What is a DDoS attack?
```

**Step 4:** Wait for analysis and report. System will show:

```
╔════════════════════════════════════════════════════════════════════════╗
║                     THREAT INTELLIGENCE REPORT                        ║
╚════════════════════════════════════════════════════════════════════════╝

📋 REPORT METADATA
  ├─ Timestamp: 2026-02-05 10:30:45
  ├─ Query: What is a DDoS attack?
  ├─ Threats Found: 1
  └─ Confidence: High

📌 THREAT SUMMARY
  Name: DDoS (Distributed Denial of Service)
  Category: Network Attack
  Risk Level: High
  Description: ...

📊 ANALYSIS
  Impact: Can compromise network availability
  Detection: Monitor traffic patterns...
  Mitigation: Implement rate limiting...

════════════════════════════════════════════════════════════════════════
Save report? (y/n): y
```

**Step 5:** If you want to save, type `y` and give filename:

```
Save report? (y/n): y
📁 Report filename (default: threat_report.txt): ddos_attack_analysis.txt
✅ Report saved to: ddos_attack_analysis.txt
```

**Step 6:** Ask another question OR type `quit` to return to menu:

```
Ask a threat question, press Enter: What is SQL injection?
```

Or exit this mode:

```
Ask a threat question, press Enter: quit
Returning to main menu...
```

---

## ❓ EXAMPLE 2: Single Query (Option 2)

### Step-by-Step:

**Step 1:** Type `2` at main menu:

```
👉 Enter option (1-4) or 'q' to quit: 2
```

**Step 2:** You will see:

```
❓ SINGLE QUERY MODE
================================================================================
Enter your threat question (or type 'skip' to go back):

🔍 Your question: 
```

**Step 3:** Type your question:

```
🔍 Your question: How is SSH-Patator attack detected?
```

**Step 4:** System analyzes and shows report, then returns to menu

---

## 📄 EXAMPLE 3: Save Report (Option 3)

### Step-by-Step:

**Step 1:** Type `3` at main menu:

```
👉 Enter option (1-4) or 'q' to quit: 3
```

**Step 2:** You will see:

```
📄 SAVE REPORT MODE
================================================================================
Generate analysis and save to file.

🔍 Threat question: 
```

**Step 3:** Type your question:

```
🔍 Threat question: What are the indicators of SQL injection attack?
```

**Step 4:** Enter filename to save:

```
📁 Output filename (default: threat_report.txt): sql_injection_report.txt
```

**Step 5:** System generates and saves automatically:

```
⏳ Generating and saving to sql_injection_report.txt...
✅ Report saved: sql_injection_report.txt (45.2 KB)
```

**Step 6:** You return to main menu

---

## 🧪 EXAMPLE 4: Run Tests (Option 4)

### Step-by-Step:

**Step 1:** Type `4` at main menu:

```
👉 Enter option (1-4) or 'q' to quit: 4
```

**Step 2:** System runs all tests automatically:

```
🧪 TEST MODE
================================================================================
Running comprehensive system tests...

✅ Test 1/5: Semantic Search Engine... PASS
✅ Test 2/5: RAG Prompt Builder... PASS
✅ Test 3/5: Threat Analysis... PASS
✅ Test 4/5: Report Generation... PASS
✅ Test 5/5: Offline Functionality... PASS

All tests passed! ✅
```

**Step 3:** Returns to main menu

---

## 🎯 Complete Workflow Example

Here's a complete session:

```bash
# 1. Start the program
$ python3 m07-9.py

🚀 SMART CYBER THREAT ANALYZER - Quick Launch
================================================================================

📋 SELECT AN OPTION:

  [1] 🔄 Interactive Analysis (Multi-query, save reports)
  [2] ❓ Single Query (Ask one question)
  [3] 📄 Save Report (Analyze & export to file)
  [4] 🧪 Run Tests (Verify system)

👉 Enter option (1-4) or 'q' to quit: 1

# 2. Start Interactive Mode
🔄 INTERACTIVE ANALYSIS MODE
Enter threat questions. Save reports after each analysis.
Type 'quit' or 'exit' to end.

Ask a threat question, press Enter: What is DDoS?

# 3. System analyzes...
[Analysis output...]

Save report? (y/n): y
📁 Report filename: ddos_analysis.txt
✅ Saved!

# 4. Ask another question
Ask a threat question, press Enter: What is Port Scanning?

[Analysis output...]

Save report? (y/n): n

# 5. Exit mode
Ask a threat question, press Enter: quit
Returning to main menu...

# 6. Back to menu
👉 Enter option (1-4) or 'q' to quit: q

👋 Thank you! Goodbye!

# Program ends
$
```

---

## ⌨️ Keyboard Controls

| Command | What it does |
|---------|-------------|
| `1`, `2`, `3`, `4` | Select an option |
| `q` or `quit` | Exit to desktop |
| `help` | Show quick start guide |
| `Ctrl+C` | Force exit (emergency) |

---

## 📂 Output Files

When you save reports, files are created in current directory:

```
threat_report.txt          ← Default filename
ddos_analysis.txt          ← Custom filename
sql_injection_report.txt   ← Custom filename
```

View saved reports:

```bash
# On Linux/Mac:
cat threat_report.txt

# View in VS Code:
code threat_report.txt
```

---

## 🐛 Troubleshooting

### Problem: "sh: 1: python: not found"
**Solution:** Make sure you use `python3` not `python`
```bash
python3 m07-9.py  ✅ CORRECT
python m07-9.py   ❌ WRONG
```

### Problem: "ModuleNotFoundError"
**Solution:** Install missing packages
```bash
pip install transformers torch faiss-cpu sentence-transformers pandas
```

### Problem: No output after typing answer
**Solution:** Press Enter after typing!
```
🔍 Your question: DDoS attack   [PRESS ENTER]
```

### Problem: Menu not responding
**Solution:** Try Ctrl+C and start again
```bash
Ctrl+C
python3 m07-9.py
```

---

## 💡 Pro Tips

✅ **Save reports for documentation** - Use Option 3 to create analysis reports
✅ **Batch questions** - Use Option 1 to ask multiple questions at once
✅ **Run tests first** - Use Option 4 to verify system works
✅ **Quick checks** - Use Option 2 for fast answers

---

## 📊 What Questions Can You Ask?

✅ Types of attacks
- "What is DDoS?"
- "Explain SQL injection"
- "What is SSH-Patator?"

✅ Detection methods
- "How to detect DDoS attack?"
- "What are indicators of port scanning?"

✅ Mitigation strategies
- "How to prevent SQL injection?"
- "What are DDoS protection methods?"

✅ Generic threats
- "What are network attacks?"
- "List common security threats"

---

**Enjoy your threat analysis! 🎯**
