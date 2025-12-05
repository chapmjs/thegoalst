"""
Streamlit App: The Goal - Production Optimization
Interactive optimization model based on Eliyahu Goldratt's Theory of Constraints
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from the_goal_optimization import create_goal_optimization_model

# Page configuration
st.set_page_config(
    page_title="The Goal - Production Optimization",
    page_icon="🏭",
    layout="wide"
)

# Header
st.markdown("""
<div style="background-color: #1e3a8a; color: white; padding: 20px; margin-bottom: 20px; border-radius: 8px;">
    <h1 style="margin: 0;">The Goal: Production Scheduling Optimization</h1>
    <p style="margin: 5px 0 0 0; font-style: italic;">Based on Eliyahu Goldratt's Theory of Constraints</p>
</div>
""", unsafe_allow_html=True)

# Sidebar with inputs
st.sidebar.header("📊 Model Parameters")
st.sidebar.markdown("---")

st.sidebar.subheader("🏭 Work Center Capacities (hours/week)")
machining_capacity = st.sidebar.slider(
    "Machining Center:",
    min_value=100, max_value=300, value=200, step=10
)

heat_treatment_capacity = st.sidebar.slider(
    "Heat Treatment (Bottleneck):",
    min_value=80, max_value=240, value=160, step=10
)

assembly_capacity = st.sidebar.slider(
    "Assembly Center:",
    min_value=100, max_value=300, value=180, step=10
)

st.sidebar.markdown("---")
st.sidebar.subheader("📦 Product Parameters")

demand_a = st.sidebar.slider(
    "Max Demand - Product A:",
    min_value=0, max_value=100, value=50, step=5
)

demand_b = st.sidebar.slider(
    "Max Demand - Product B:",
    min_value=0, max_value=150, value=80, step=5
)

profit_a = st.sidebar.slider(
    "Profit per unit - Product A ($):",
    min_value=50, max_value=150, value=90, step=5
)

profit_b = st.sidebar.slider(
    "Profit per unit - Product B ($):",
    min_value=30, max_value=100, value=60, step=5
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
**Theory of Constraints Concepts:**
- Bottleneck determines system throughput
- Non-bottlenecks should support the bottleneck
- Focus improvement efforts on the constraint
""")

# Run optimization
results, model = create_goal_optimization_model(
    heat_treatment_capacity=heat_treatment_capacity,
    machining_capacity=machining_capacity,
    assembly_capacity=assembly_capacity,
    demand_a=demand_a,
    demand_b=demand_b,
    profit_a=profit_a,
    profit_b=profit_b
)

# Main content area
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("🎯 Optimal Production Plan")
    
    # Maximum Throughput
    st.markdown(f"""
    <div style="background-color: #dbeafe; padding: 15px; border-radius: 8px; margin-bottom: 15px;">
        <h3 style="margin-top: 0; color: #1e40af;">Maximum Throughput: ${results['total_throughput']:,.2f}</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Product cards
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown(f"""
        <div style="background-color: #f0fdf4; padding: 15px; border-radius: 8px; border-left: 4px solid #16a34a;">
            <h4 style="margin-top: 0; color: #15803d;">Product A</h4>
            <p style="font-size: 24px; font-weight: bold; margin: 10px 0;">{results['product_a']:.2f} units</p>
            <p style="color: #666; margin: 0;">Contribution: ${results['product_a'] * profit_a:,.2f}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_b:
        st.markdown(f"""
        <div style="background-color: #fef3c7; padding: 15px; border-radius: 8px; border-left: 4px solid #f59e0b;">
            <h4 style="margin-top: 0; color: #d97706;">Product B</h4>
            <p style="font-size: 24px; font-weight: bold; margin: 10px 0;">{results['product_b']:.2f} units</p>
            <p style="color: #666; margin: 0;">Contribution: ${results['product_b'] * profit_b:,.2f}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Bottleneck identification
    st.markdown(f"""
    <div style="background-color: #fee2e2; padding: 15px; border-radius: 8px; margin-top: 15px; border-left: 4px solid #dc2626;">
        <h4 style="margin-top: 0; color: #991b1b;">🔍 System Bottleneck</h4>
        <p style="font-size: 18px; font-weight: bold; margin: 0;">{results['bottleneck']}</p>
        <p style="color: #666; margin: 5px 0 0 0; font-style: italic;">
            "An hour lost at the bottleneck is an hour lost for the entire system" - The Goal
        </p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.subheader("📈 Work Center Utilization")
    
    work_centers = ['Machining', 'Heat Treatment', 'Assembly']
    used = [
        results['machining_used'],
        results['heat_treatment_used'],
        results['assembly_used']
    ]
    capacity = [
        results['machining_capacity'],
        results['heat_treatment_capacity'],
        results['assembly_capacity']
    ]
    utilization = [
        results['machining_utilization'],
        results['heat_treatment_utilization'],
        results['assembly_utilization']
    ]
    
    # Determine colors based on utilization
    colors = ['#10b981' if u < 95 else '#ef4444' for u in utilization]
    
    fig = go.Figure()
    
    # Add capacity bars
    fig.add_trace(go.Bar(
        name='Available Capacity',
        x=work_centers,
        y=capacity,
        marker_color='#e5e7eb',
        text=[f'{c:.0f}h' for c in capacity],
        textposition='outside'
    ))
    
    # Add used capacity bars
    fig.add_trace(go.Bar(
        name='Used Capacity',
        x=work_centers,
        y=used,
        marker_color=colors,
        text=[f'{u:.1f}h<br>({p:.1f}%)' for u, p in zip(used, utilization)],
        textposition='inside'
    ))
    
    fig.update_layout(
        barmode='overlay',
        title='Capacity Utilization by Work Center',
        yaxis_title='Hours',
        showlegend=True,
        height=400,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)

# Constraint analysis section
st.markdown("---")
st.subheader("🔬 Constraint Sensitivity Analysis")

df = results['constraints_df'].copy()
df['Shadow_Price'] = df['Shadow_Price'].apply(lambda x: f"${x:.2f}" if pd.notna(x) else "N/A")
df['Slack'] = df['Slack'].apply(lambda x: f"{x:.2f}" if pd.notna(x) else "N/A")
df['Constraint'] = df['Constraint'].str.replace('_', ' ').str.title()

st.dataframe(df, use_container_width=True)

st.markdown("""
**Shadow Price Interpretation:**
- Shows the value of one additional unit of the constraint
- For capacity constraints: value of one more hour
- Helps identify where investments would be most valuable

**Slack:**
- Amount of unused capacity in each constraint
- Zero slack = binding constraint (bottleneck)
""")

# Educational content
st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    st.subheader("📚 Key Concepts from The Goal")
    st.markdown("""
    **Goldratt's Five Focusing Steps:**
    
    1. **IDENTIFY** the system's constraint(s)
    2. **EXPLOIT** the constraint(s)
    3. **SUBORDINATE** everything else to the above decision
    4. **ELEVATE** the system's constraint(s)
    5. **Repeat** - Don't let inertia become the constraint
    
    **Core Metrics:**
    - **Throughput**: Rate of generating money through sales
    - **Inventory**: Money invested in things to sell
    - **Operating Expense**: Money spent to convert inventory into throughput
    
    **Key Insight**: Local optimums ≠ Global optimum. Optimizing non-bottlenecks doesn't improve system throughput!
    """)

with col2:
    st.subheader("🎓 Discussion Questions for Teams")
    st.markdown("""
    1. **What happens to throughput if you increase the bottleneck capacity by 20%?**
       - Try adjusting the Heat Treatment capacity slider
    
    2. **Should we increase capacity at non-bottleneck work centers?**
       - Consider the relationship between utilization and throughput
    
    3. **What's the value of one additional hour at each work center?**
       - Look at the shadow prices in the constraint analysis
    
    4. **How does product mix affect total throughput?**
       - Experiment with different profit margins
    
    5. **What if demand constraints are binding instead of capacity?**
       - Try increasing demand limits - what changes?
    
    6. **How does this relate to the Herbie hiking analogy from the book?**
       - Consider how the bottleneck determines the pace
    """)
