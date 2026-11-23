import numpy as np
import pandas as pd


def process_internal_transfers(df, organization, rules):
    """
    Create mirror transactions for internal transfers.
    Original transactions remain unchanged.
    """

    result_rows = []

    for index, source in df.iterrows():

        result_rows.append(source.to_dict())

        matched_rules = []

        for rule in rules:
            source_column = rule['source_column']

            if pd.isna(source[source_column]):
                continue

            if source['Item'] != 'вп':
                continue

            if 'agent' in rule and source['Agent'] != rule['agent']:
                continue

            if 'agents' in rule and source['Agent'] not in rule['agents']:
                continue

            if 'purpose' in rule and source['Purpose'] != rule['purpose']:
                continue

            if (
                'exclude_purpose' in rule
                and source['Purpose'] in rule['exclude_purpose']
            ):
                continue

            matched_rules.append(rule)

        if len(matched_rules) > 1:
            raise ValueError(
                f"Multiple transfer rules matched transaction "
                f"at index {index}: {source['Agent']}, {source['Purpose']}"
            )

        if not matched_rules:
            continue

        rule = matched_rules[0]
        amount = source[rule['source_column']]

        transfer = source.copy()

        transfer['Inc'] = np.nan
        transfer['Exp'] = np.nan
        transfer[rule['target_column']] = amount
        transfer['Agent'] = organization
        transfer['Purpose'] = rule['transfer_purpose']
        transfer['Item'] = 'вп'
        transfer['Status'] = rule['target_status']
        transfer['comiss'] = np.nan
        transfer['Full_Name'] = rule['target_full_name']

        result_rows.append(transfer.to_dict())

        commission_rate = rule.get('commission_rate')

        if commission_rate is not None:
            commission = source.copy()

            commission['Inc'] = np.nan
            commission['Exp'] = amount * commission_rate
            commission['Agent'] = 'Налоговая'
            commission['Purpose'] = 'комиссия за перевод'
            commission['Item'] = 'комиссия'
            commission['Status'] = rule['target_status']
            commission['comiss'] = np.nan
            commission['Full_Name'] = rule['target_full_name']

            result_rows.append(commission.to_dict())

    return pd.DataFrame(
        result_rows,
        columns=df.columns
    ).reset_index(drop=True)