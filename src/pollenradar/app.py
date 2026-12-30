import streamlit as st

from pollenradar.views.dashboard import view as dashboard
from pollenradar.views.regional import view as regional
from pollenradar.views.today import view as today
from pollenradar.views.weekly import view as weekly


def main() -> None:
    st.set_page_config(
        page_title="PollenRadar Analytics",
        layout="wide",
    )

    st.title("PollenRadar Analytics")
    st.write("Analyse und Visualisierung von Pollendaten.")

    tab_dashboard, tab_today, tab_weekly, tab_regional = st.tabs(
        [
            "Dashboard",
            "Heute",
            "Wochenübersicht",
            "Regionalvergleich",
        ]
    )

    with tab_dashboard:
        dashboard.render()

    with tab_today:
        today.render()

    with tab_weekly:
        weekly.render()

    with tab_regional:
        regional.render()


if __name__ == "__main__":
    main()
