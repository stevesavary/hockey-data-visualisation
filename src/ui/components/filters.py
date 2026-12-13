import streamlit as st


def situation_filter(key: str) -> str | None:
    situation_filters = {
        'Total': None,
        'Even Strength': 'EQ',
        'Power Play': 'PP',
        'Shorthanded': 'PK'
    }
    selected_situation = st.segmented_control(
        'Situation Selection',
        options=list(situation_filters.keys()),
        default='Total',
        required=True,
        label_visibility='collapsed',
        key=f'sb_sit_{key}'
    )
    return situation_filters[selected_situation]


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