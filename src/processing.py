
"""Common processing functions for bank statements."""

import re
import numpy as np
import pandas as pd


# ============================================================
# 1. AGENT NAME RECOGNITION
# ============================================================

AGENT_PATTERNS = [
    # 0. ПАО ТЕХНОПАРК => ТЕХНОПАРК, ПАО
    r'(?i)^(?:.*\b)?(П?АО|ООО|ГУП)(?:\s+|\s*")([^"]+)"?',

    # 1. ПАО БАНК-ПРИМЕР//ЛАРИОНОВ ГЕННАДИЙ ПЕТРОВИЧ//РОССИЯ...
    #    => Ларионов Г.
    r'//([\w-]+)\s+(\w)\w*\s+(?:\w)\w*//',

    # 2. Индивидуальный ПРЕДПРИНИМАТЕЛЬ Седов Павел Игоревич
    #    => Седов П.И., ИП
    r'(?i)^(и)(?:ндивидуальный)?\s*(п)(?:редприниматель)?\s*(\w+)\s+(\w)\w*\s*(\w)?\w*',

    # 3. Верещагина Нина Олеговна (ИП) => Верещагина Н.О., ИП
    r'^([\w-]+)\s+(\w)\w*\s*(\w)?\w*\s*\((ИП)\)$',

    # 4. КОРШУНОВ ДЕНИС СЕРГЕЕВИЧ => Коршунов Д.С.
    r'([\w-]+)\s+(\w)\w*\s+(\w)\w*$',

    # 5. ООО "ТД "ЗАРЯ" => ЗАРЯ, ТД, ООО
    r'^([\w-]{2,3})\s+"?(.*)\s+"(.*)"',

    # 6. Наименования, содержащие ФНС
    r'(?i)\w*\s*(?:и?)\s*(ф)(?:едеральной)?\s*(н)(?:алоговой)?\s*(с)(?:лужбы)?\s*(?:россии)?\s*\w*\s*',

    # 7. ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ "ВЕРТА2" => ВЕРТА2, ООО
    r'(\w)\w{3,}|\"([^\"]+)\"',

    # 8. Межрегиональное операционное УФК (КАЗНАЧЕЙСТВО РОССИИ)
    #    => Межрегиональное операционное УФК
    r'^.+?(?=\s*\()',

    # 9. ООО "ВИКТОР" => ВИКТОР, ООО
    r'(?i)^(?:.*\b)?(ООО)(?:\s+|\s*")(ВИКТОР)(?:\s+|\s*")',

    #10 'Московский банк Сбербанка России' | 'СИБИРСКИЙ БАНК ПАО СБЕРБАНК'
    r'(?i)^(?:.*\b)?(Москов|СИБИР)(ский)\s+банк\s+(?:|\w*\s+)(Сбербанк)(?:а)?(?:|\s*)',
]


def extract_agent(row):
    """
    Extract and format counterparty name.
    """
    matches = []

    for pattern in AGENT_PATTERNS:
        match = re.findall(pattern, row)
        matches.append(match)

    return '{}{} {}, ПАО'.format(matches[10][0][0], matches[10][0][1], matches[10][0][2]) if matches[10] else \
        '{}, {}'.format(matches[9][0][1], matches[9][0][0]) if matches[9] else \
        '{}, {}, {}'.format(matches[5][0][2], matches[5][0][1], matches[5][0][0]) if matches[5] else \
        '{} {}.'.format(matches[1][0][0].capitalize(), matches[1][0][1]) if matches[1] else \
        '{}, {}'.format(matches[0][0][1], matches[0][0][0]) if matches[0] else \
        '{} {}.{}., {}{}'.format(matches[2][0][2].capitalize(), matches[2][0][3], matches[2][0][4], matches[2][0][0], matches[2][0][1]) if matches[2] else \
        '{} {}.{}., {}'.format(matches[3][0][0].capitalize(), matches[3][0][1], matches[3][0][2], matches[3][0][3]) if matches[3] else \
        '{}{}{}'.format(matches[6][0][0].upper(),matches[6][0][1].upper(),matches[6][0][2]).upper() if matches[6] else \
        '{} {}.{}.'.format(matches[4][0][0].capitalize(), matches[4][0][1], matches[4][0][2]) if matches[4] else \
        '{}, {}'.format([mat[1] for mat in matches[7] if mat[1]][0],
                        ''.join(map(str, [mat[0] for mat in matches[7] if
                                          mat[0]]))) if '"' in row else \
        '{}'.format(matches[8][0]) if matches[8] else \
        row


# ============================================================
# 2. PAYMENT PURPOSE RECOGNITION
# ============================================================

PURPOSE_PATTERNS = [
    # Online services and platforms
    r'(?i)SBERMARKET',
    r'(?i)FACEBK',
    r'(?i)YANDEX',
    r'(?i)BUSINE',

    # Incoming payments and utility payments
    r'(?i)зачисление',
    r'(?i)за\s*коммун',

    # Payments and refunds
    r'(?i)опл(?:ат|.)',
    r'(?i)возвр(?:ат|.)?',
    r'(?i)GOROD\s+MOSKVA',
    r'(?i)плат[аеё]ж?',

    # Bank commissions and loan repayments
    r'(?i)ком(?:ис|\s*-\s*я)',
    r'(?i)погашение(?:\s*просроч(?:енного|.)|)\s*основ(?:ного|.)\s*долга',
    r'(?i)погашение(?:\s*просроч(?:енных|.)|)\s*процентов',

    # Accounts, compensation and credit
    r'(?i)(?:ра)?сч[её]т',
    r'(?i)возм',
    r'(?i)выдача\s*кредита',

    # Taxes, contributions and transfers
    r'(?i)взнос',
    r'(?i)налог',
    r'(?i)перевод\s*собственных',
    r'(?i)исполнение\s*поручения',
    r'(?i)о\s*взыскании',
    r'(?i)взыскание',
    r'(?i)усн',

    # Other payment purposes
    r'(?i)за\s*аренду',
    r'(?i)испр.',
    r'(?i)1234567890',
    r'(?i)аванс',
]


def extract_pur(row):
    """
    Extract a matching keyword from payment purpose.
    """
    matches = [re.findall(pattern, row) for pattern in PURPOSE_PATTERNS]
    matches = [match[0] for match in matches if match]

    return matches[0].lower() if matches else row
