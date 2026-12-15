import streamlit as st


def strength_filter(key: str) -> str | None:
    strength_filters = {
        'All Strength': None,
        'Even Strength': 'EQ',
        'Power Play': 'PP',
        'Shorthanded': 'PK'
    }
    return dropdown_filter(strength_filters, None, 150, key)


def dropdown_filter(options: dict, all_label: str | None, width: int, key: str) -> str | None:
    if all_label is not None:
        options = {
            all_label: None,
            **options
        }
    filter_value = st.selectbox(
        label='Filter',
        options=list(options.keys()),
        width=width,
        label_visibility='collapsed',
        key=f'sb_sit_{key}'
    )
    return options[filter_value]