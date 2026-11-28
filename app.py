import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output

df = pd.read_parquet("dashboard_data.parquet")

counties = sorted(df['county_name'].unique())
categories = sorted(df['category_name'].unique())
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

app = Dash(__name__)
app.title = "Iowa Liquor Sales Dashboard (2026 YTD)"

CARD_STYLE = {
    'backgroundColor': '#ffffff',
    'padding': '18px',
    'borderRadius': '10px',
    'boxShadow': '0 2px 6px rgba(0,0,0,0.08)',
    'flex': '1',
    'textAlign': 'center'
}

app.layout = html.Div(
    style={'backgroundColor': '#f4f6f9', 'minHeight': '100vh', 'padding': '24px', 'fontFamily': 'Segoe UI, sans-serif'},
    children=[
        # Header
        html.Div([
            html.H1("Iowa Liquor Wholesale Sales Dashboard", style={'margin': '0', 'color': '#1e293b'}),
            html.P("2026 Year-to-Date Analysis (Jan – Oct 2026) | B2B State Distribution Data",
                   style={'margin': '6px 0 20px 0', 'color': '#64748b'})
        ]),

        html.Div(
            style={'display': 'flex', 'gap': '16px', 'marginBottom': '20px', 'flexWrap': 'wrap'},
            children=[
                html.Div([
                    html.Label("Filter by County:", style={'fontWeight': '600', 'color': '#334155'}),
                    dcc.Dropdown(
                        id='county-filter',
                        options=[{'label': c, 'value': c} for c in counties],
                        multi=True,
                        placeholder="All Counties"
                    )
                ], style={'flex': '1', 'minWidth': '250px'}),

                html.Div([
                    html.Label("Filter by Category:", style={'fontWeight': '600', 'color': '#334155'}),
                    dcc.Dropdown(
                        id='category-filter',
                        options=[{'label': c, 'value': c} for c in categories],
                        multi=True,
                        placeholder="All Categories"
                    )
                ], style={'flex': '1', 'minWidth': '250px'}),
            ]
        ),

        html.Div(
            style={'display': 'flex', 'gap': '16px', 'marginBottom': '24px', 'flexWrap': 'wrap'},
            children=[
                html.Div([html.P("Total Revenue", style={'color': '#64748b', 'margin': '0'}),
                          html.H2(id='kpi-revenue', style={'color': '#0f172a', 'margin': '8px 0 0 0'})], style=CARD_STYLE),
                html.Div([html.P("Gross Profit", style={'color': '#64748b', 'margin': '0'}),
                          html.H2(id='kpi-profit', style={'color': '#16a34a', 'margin': '8px 0 0 0'})], style=CARD_STYLE),
                html.Div([html.P("Avg Profit Margin", style={'color': '#64748b', 'margin': '0'}),
                          html.H2(id='kpi-margin', style={'color': '#2563eb', 'margin': '8px 0 0 0'})], style=CARD_STYLE),
                html.Div([html.P("Bottles Sold", style={'color': '#64748b', 'margin': '0'}),
                          html.H2(id='kpi-bottles', style={'color': '#7c3aed', 'margin': '8px 0 0 0'})], style=CARD_STYLE),
            ]
        ),

        html.Div(
            style={'display': 'grid', 'gridTemplateColumns': 'repeat(auto-fit, minmax(480px, 1fr))', 'gap': '20px'},
            children=[
                html.Div(dcc.Graph(id='monthly-trend-chart'), style={**CARD_STYLE, 'textAlign': 'left', 'padding': '10px'}),
                html.Div(dcc.Graph(id='dow-chart'), style={**CARD_STYLE, 'textAlign': 'left', 'padding': '10px'}),
                html.Div(dcc.Graph(id='top-categories-chart'), style={**CARD_STYLE, 'textAlign': 'left', 'padding': '10px'}),
                html.Div(dcc.Graph(id='top-counties-chart'), style={**CARD_STYLE, 'textAlign': 'left', 'padding': '10px'}),
            ]
        )
    ]
)

@app.callback(
    Output('kpi-revenue', 'children'),
    Output('kpi-profit', 'children'),
    Output('kpi-margin', 'children'),
    Output('kpi-bottles', 'children'),
    Output('monthly-trend-chart', 'figure'),
    Output('dow-chart', 'figure'),
    Output('top-categories-chart', 'figure'),
    Output('top-counties-chart', 'figure'),
    Input('county-filter', 'value'),
    Input('category-filter', 'value')
)
def update_dashboard(selected_counties, selected_categories):
    dff = df.copy()
    if selected_counties:
        dff = dff[dff['county_name'].isin(selected_counties)]
    if selected_categories:
        dff = dff[dff['category_name'].isin(selected_categories)]

    total_rev = dff['revenue'].sum()
    total_prof = dff['profit'].sum()
    avg_margin = (total_prof / total_rev * 100) if total_rev > 0 else 0
    total_bottles = dff['bottles'].sum()

    kpi_rev = f"${total_rev / 1e6:,.2f}M"
    kpi_prof = f"${total_prof / 1e6:,.2f}M"
    kpi_margin = f"{avg_margin:.2f}%"
    kpi_bottles = f"{total_bottles / 1e6:,.2f}M"

    monthly = dff.groupby('year_month', as_index=False)[['revenue', 'profit']].sum()
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(x=monthly['year_month'], y=monthly['revenue'] / 1e6,
                                   mode='lines+markers', name='Revenue ($M)', line=dict(color='#2563eb', width=3)))
    fig_trend.add_trace(go.Scatter(x=monthly['year_month'], y=monthly['profit'] / 1e6,
                                   mode='lines+markers', name='Gross Profit ($M)', line=dict(color='#16a34a', width=3)))
    fig_trend.update_layout(
        title=dict(text='Monthly Revenue & Profit Trend ($M)', y=0.96),
        template='plotly_white',
        margin=dict(l=40, r=20, t=85, b=40),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='left', x=0)
    )

    dow = dff.groupby('day_of_week')['revenue'].sum().reindex(day_order).fillna(0).reset_index()
    dow['revenue_m'] = dow['revenue'] / 1e6
    fig_dow = px.bar(dow, x='day_of_week', y='revenue_m', title='Wholesale Revenue by Day of Week ($M)',
                     template='plotly_white', color='revenue_m', color_continuous_scale='Blues')
    fig_dow.update_layout(coloraxis_showscale=False, xaxis_title='', yaxis_title='Revenue ($M)',
                          margin=dict(l=40, r=20, t=50, b=40))
    
    top_cat = dff.groupby('category_name', as_index=False)['revenue'].sum().nlargest(10, 'revenue')
    top_cat['revenue_m'] = top_cat['revenue'] / 1e6
    fig_cat = px.bar(top_cat.sort_values('revenue_m'), x='revenue_m', y='category_name', orientation='h',
                     title='Top 10 Liquor Categories by Revenue ($M)', template='plotly_white',
                     color='revenue_m', color_continuous_scale='Teal')
    fig_cat.update_layout(coloraxis_showscale=False, xaxis_title='Revenue ($M)', yaxis_title='',
                          margin=dict(l=20, r=20, t=50, b=40))

    top_cnty = dff.groupby('county_name', as_index=False)['revenue'].sum().nlargest(10, 'revenue')
    top_cnty['revenue_m'] = top_cnty['revenue'] / 1e6
    fig_cnty = px.bar(top_cnty.sort_values('revenue_m'), x='revenue_m', y='county_name', orientation='h',
                      title='Top 10 Counties by Revenue ($M)', template='plotly_white',
                      color='revenue_m', color_continuous_scale='Purp')
    fig_cnty.update_layout(coloraxis_showscale=False, xaxis_title='Revenue ($M)', yaxis_title='',
                           margin=dict(l=20, r=20, t=50, b=40))

    return kpi_rev, kpi_prof, kpi_margin, kpi_bottles, fig_trend, fig_dow, fig_cat, fig_cnty


if __name__ == '__main__':
    app.run(debug=True)