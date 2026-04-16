# developed by Fouad Zablith

import streamlit as st
import pandas as pd
import pydeck as pdk
from PIL import Image

DATA_PATH = 'CholeraPumps_Deaths.xls'
IMAGE_PATH = 'Snow-cholera-map-1.jpg'

@st.cache_data
def load_cholera_data(path):
    data = pd.read_excel(path)
    df = pd.DataFrame(data, columns=['count', 'geometry'])
    df = df.replace({'<Point><coordinates>': '', '</coordinates></Point>': ''}, regex=True)
    split = df['geometry'].str.split(',', n=1, expand=True)
    df['lon'] = split[0].astype(float)
    df['lat'] = split[1].astype(float)
    df = df.drop(columns=['geometry'])
    return df

st.set_page_config(page_title="John Snow Cholera Map", layout="wide")

st.header("John Snow's 1854 Cholera Deaths Map in London")
st.write("This app recreates Snow's famous infection map with a single clear map style, showing accurate pump and death locations.")

with st.sidebar:
    st.title('Controls')
    death_to_filter = st.slider('Minimum number of deaths', 0, 15, 2)
    show_pumps = st.checkbox('Show pump locations', value=True)
    pump_radius = st.slider('Pump marker radius', 0, 20, 4)
    show_original_map = st.checkbox('Show original John Snow map', value=True)
    st.markdown('---')
    st.markdown(
        '''Data source: `CholeraPumps_Deaths.xls`

Original map: `Snow-cholera-map-1.jpg`'''
    )

try:
    df = load_cholera_data(DATA_PATH)
except FileNotFoundError:
    st.error(f'Could not find data file: {DATA_PATH}')
    st.stop()

filtered_df = df[df['count'] >= death_to_filter]
pumps_df = df[df['count'] == -999]

st.subheader(f'Map of deaths with count ≥ {death_to_filter}')

total_deaths = int(filtered_df[filtered_df['count'] > 0]['count'].sum())
visible_points = len(filtered_df)
pump_count = len(pumps_df)

col1, col2, col3 = st.columns(3)
col1.metric('Visible death points', visible_points)
col2.metric('Total death count', total_deaths)
col3.metric('Pump locations', pump_count)

layers = [
    pdk.Layer(
        'ScatterplotLayer',
        data=filtered_df,
        get_position='[lon, lat]',
        get_color='[200, 30, 0, 180]',
        get_radius='count',
        radius_scale=4,
        radius_min_pixels=1,
        radius_max_pixels=12,
        pickable=True,
        auto_highlight=True,
    )
]

if show_pumps and pump_radius > 0:
    layers.append(
        pdk.Layer(
            'ScatterplotLayer',
            data=pumps_df,
            get_position='[lon, lat]',
            get_color='[0, 0, 255, 180]',
            get_radius=pump_radius,
            pickable=True,
            auto_highlight=True,
        )
    )

deck = pdk.Deck(
    map_style='light',
    initial_view_state=pdk.ViewState(
        latitude=51.5134,
        longitude=-0.1365,
        zoom=15.5,
        pitch=0,
    ),
    layers=layers,
    tooltip={
        'html': '<b>Count:</b> {count}<br><b>Longitude:</b> {lon}<br><b>Latitude:</b> {lat}',
        'style': {'color': 'white'},
    },
)

st.pydeck_chart(deck)

st.markdown('The red dots show the locations of deaths with a size reflecting count, and the blue dots show pump locations.')

if show_original_map:
    try:
        image = Image.open(IMAGE_PATH)
        st.subheader('Original map of John Snow')
        st.image(
            image,
            caption='Original map by John Snow showing the clusters of cholera cases in the London epidemic of 1854, drawn and lithographed by Charles Cheffins',
            width=700,
        )
    except FileNotFoundError:
        st.warning(f'Original image not found: {IMAGE_PATH}')

st.markdown('The source of the above map and more details on John Snow\'s work can be found here: [https://en.wikipedia.org/wiki/John_Snow](https://en.wikipedia.org/wiki/John_Snow)')

st.markdown("Developed by Razane Fakhry")