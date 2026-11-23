# Cash-Flow Report Automation

Consolidates several bank statements (two Alfa-Bank accounts and one
Sberbank account) into one monthly cash-flow report: every line is
classified by an income / expense article, internal transfers and bank
commissions are handled, and empty rows are left for manual entries.

## Why this project exists

It is based on a real task from my work as a finance manager: preparing the
monthly cash-flow report from up to 4-5 bank statements. Doing it by hand (consolidating the statements, formatting them,
assigning every line to an article of income or expense) took between 4 and
12 hours per period, depending on the volume of the statements. I automated
it with pandas.

**All names, tax numbers and amounts in this repository are fictional.** The
demo statements follow the layout of the real exports, but their content is
invented; the real data stays outside the repository.

## How it works

```
a081 statement ──► notebook 20240929_a081 ──► data/processed/a_081.xlsx  ─┐
a082 statement ──► notebook 20240929_a082 ──► data/processed/a_082.xlsx  ─┼─► notebook 20240930_merge ──► tot24_08.xlsx
sb081 statement ─► notebook 20240930_sb081 ─► data/processed/sb_081.xlsx ─┘
```

There is one notebook for every bank statement (the layouts of Alfa-Bank and
Sberbank differ) and one notebook that merges the results. Each of the three
statement notebooks follows the same steps:

1. **Load the statement** and give the columns standard names.
2. **Recognize the counterparty** from its free-text name and write it as
   `NAME, LEGAL FORM` (for example `ЗАРЯ, ТД, ООО`), so lists can be sorted and
   filtered by the name itself and not by `ООО` / `ИП`
   (`extract_agent` in `src/processing.py`).
3. **Recognize the payment purpose**: a keyword is found in the text
   (`extract_pur` in `src/processing.py`).
4. **Find the article of income / expense** in the dictionary
   `data/sample/agents.csv` (columns `Name`, `Ext_pur`, `Item`). A counterparty
   that is not in the dictionary is asked for in the notebook and can be saved
   to the dictionary, so the next report recognizes it automatically.
5. **Extract the bank commission** written in the payment purpose.
6. **Add two lines for the month**: the commission credited back to revenue and
   the commission as an expense.
7. **Internal transfers**: for transfers between the company and its owners a
   mirror line for the other side is added, with a transfer commission where
   the rule has one (`process_internal_transfers` in `src/transfers.py`; the
   rules are defined in the notebook).
8. **Save** the processed statement to Excel.

The merge notebook joins the three tables and leaves **8 blank rows for every
date** for entries made by hand (reports of persons responsible for goods, the
cash journal). The final report has the columns
`Date, Inc, Exp, Agent, Purpose, Item, Status`.

## Run it

```bash
pip install -r requirements.txt
jupyter notebook
```

Open the notebooks in `notebooks/` in this order and choose *Kernel -> Restart
& Run All* in each: `20240929_a081`, `20240929_a082`, `20240930_sb081`,
`20240930_merge`. Near the end of every statement notebook the dictionary step
asks `Save changes to the dictionary? (y/n)` - type `n` and press Enter (the
demo data has no unknown counterparties). The processed files and the final
report are written to `data/processed/` (not tracked by Git).

The month and the year of the report are set at the top of every notebook
(`order_period`, `year`).

## Project structure

```
notebooks/
  20240929_a081.ipynb    Alfa-Bank account 081
  20240929_a082.ipynb    Alfa-Bank account 082
  20240930_sb081.ipynb   Sberbank account 081
  20240930_merge.ipynb   merge into the final report
src/
  processing.py          recognition of counterparties and payment purposes
  transfers.py           mirror lines for internal transfers
data/sample/             fictional dictionary and statements (August 2024)
```

## Known limitations

The three statement notebooks share most of their steps, so about a hundred
lines are repeated. A natural next step is to move the common steps into
functions; I kept them as notebooks because every step and every table can be
seen and checked on its own.

## How this repository was prepared

The logic and the code are mine; I wrote them for the real task above. For the
public version I replaced the real names with fictional ones and generated the
demo statements and the demo dictionary, with the help of an AI assistant
(Claude). The processing code was not changed apart from names and paths; at
the end of every notebook I added a cell that shows the first rows of the
result.

## Tech stack

Python, pandas, NumPy, openpyxl, Jupyter.

---

## Краткое описание проекта

Проект автоматизирует ежемесячный отчёт «Движение денежных средств»: из
нескольких банковских выписок (два счёта Альфа-банка и один счёт Сбербанка)
собирается единая таблица. Для каждой выписки есть свой ноутбук, а четвёртый
ноутбук объединяет результаты. Каждая строка относится к статье доходов или
расходов по справочнику контрагентов, внутренние переводы и комиссии банка
обрабатываются по правилам, а для ручного ввода (отчёты МОЛ, кассовый журнал)
после каждой даты оставляются 8 пустых строк. Вручную на это уходило от 4 до
12 часов за период, в зависимости от объёма выписок.

Все названия, ИНН и суммы в репозитории вымышленные. Запуск: `pip install -r
requirements.txt`, затем по очереди четыре ноутбука из `notebooks/` (на вопрос
про сохранение справочника отвечать `n`).
