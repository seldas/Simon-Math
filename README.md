# Simon-Math — Singapore Math CWP Workbook (Grade 5–6)

A local, paper-first Grade 5–6 **Singapore Math Challenging Word Problems** workbook inspired by *Marshall Cavendish Education Primary Mathematics: Challenging Word Problems*.

Designed to run effortlessly on a **Mac mini** (or any macOS / Windows / Linux machine) with **zero external npm dependencies** (pure Node.js >= 18).

## Included Problem Bank (1,400+ Problems)
100 mathematically verified, bilingual (English + 中文对照) problems in each of the **14 topics**:
- **Whole Numbers** (整数与四则应用: Excess & Shortage, Assumption, Model Comparison)
- **Decimals** (小数与单位换算)
- **Fractions** (分数)
- **Percentage** (百分数)
- **Ratio** (比例)
- **Rate** (工作效率与分段计费)
- **Speed** (行程与速度)
- **Algebra** (代数)
- **Area & Perimeter** (面积与周长)
- **Circles** (圆)
- **Volume** (体积)
- **Angles** (角度)
- **Data Analysis** (数据分析与平均数)
- **Mixed Problems** (综合应用题)

## Features
- **Welcome Screen + Random Picker**: Timer only starts when a problem is opened.
- **Paper-First Practice**: Large problem view, `中文对照` toggle, `🖨️ Print`, progressive `💡 Hint` + Bar Model, `👣 Reveal Next Step`, and `✅ Show Full Solution & Answer` (button turns green once viewed).
- **Self-Check & 错题本**: Prompts you to record **Got it Right** or **Need Review (错题本)** before moving to the next problem.
- **📊 Admin Dashboard**: Tracks completion percentage across all 14 categories and time spent per problem (from opening the problem until viewing the answer).
- **Optional Gemini AI Generator**: Add a Gemini API key in `⚙️ Settings` to generate brand-new problems by topic or ask follow-up questions.

## Run on Mac mini

### Option 1: Double-Click Launcher
1. Install Node.js (>= 18) if not already installed:
   ```bash
   brew install node
   ```
   *(Or download the macOS installer from https://nodejs.org)*
2. In Terminal (first time only), make the launcher executable:
   ```bash
   chmod +x Start-Simon-Math.command
   ```
3. Double-click **`Start-Simon-Math.command`** in Finder — it starts the local server and opens `http://localhost:3000` in your browser automatically.

### Option 2: Terminal
```bash
npm start
```
Then open [http://localhost:3000](http://localhost:3000).
