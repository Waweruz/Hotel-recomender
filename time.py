import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Restaurant Recommender",
    page_icon="🍽️",
    layout="wide"
)

# --------------------------
# 1. Restaurant Data
# --------------------------
@st.cache_data
def load_restaurant_data():
    data = [
        {
            "id": 1, "name": "Mama's Grill", "cuisine": "BBQ", "price": 12, "rating": 4.5,
            "area": "Downtown", "diet": "None", "ambience": "Casual",
            "open_hours": {"Breakfast": None, "Lunch": (11, 15), "Dinner": (17, 22)},
            "busy_hours": [12, 13, 18, 19, 20],
            "popular_days": ["Friday", "Saturday", "Sunday"],
            "avg_prep_time": 25
        },
        {
            "id": 2, "name": "Sushi Palace", "cuisine": "Japanese", "price": 25, "rating": 4.7,
            "area": "Westlands", "diet": "None", "ambience": "Romantic",
            "open_hours": {"Breakfast": None, "Lunch": (12, 15), "Dinner": (18, 23)},
            "busy_hours": [19, 20, 21],
            "popular_days": ["Friday", "Saturday"],
            "avg_prep_time": 30
        },
        {
            "id": 3, "name": "Veggie Delight", "cuisine": "Vegetarian", "price": 10, "rating": 4.3,
            "area": "Kilimani", "diet": "Vegan", "ambience": "Casual",
            "open_hours": {"Breakfast": (7, 11), "Lunch": (11, 16), "Dinner": None},
            "busy_hours": [8, 9, 12, 13],
            "popular_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "avg_prep_time": 15
        },
        {
            "id": 4, "name": "Burger Hub", "cuisine": "Fast Food", "price": 8, "rating": 4.0,
            "area": "CBD", "diet": "None", "ambience": "Casual",
            "open_hours": {"Breakfast": (6, 11), "Lunch": (11, 16), "Dinner": (16, 23)},
            "busy_hours": [12, 13, 18, 19],
            "popular_days": ["Saturday", "Sunday"],
            "avg_prep_time": 10
        },
        {
            "id": 5, "name": "Italiano", "cuisine": "Italian", "price": 20, "rating": 4.6,
            "area": "Karen", "diet": "Vegetarian", "ambience": "Romantic",
            "open_hours": {"Breakfast": None, "Lunch": None, "Dinner": (17, 23)},
            "busy_hours": [19, 20, 21, 22],
            "popular_days": ["Friday", "Saturday"],
            "avg_prep_time": 35
        },
        {
            "id": 6, "name": "Coffee Corner", "cuisine": "Cafe", "price": 6, "rating": 4.4,
            "area": "Downtown", "diet": "Vegetarian", "ambience": "Casual",
            "open_hours": {"Breakfast": (6, 11), "Lunch": (11, 15), "Dinner": None},
            "busy_hours": [7, 8, 9, 12],
            "popular_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "avg_prep_time": 8
        },
        {
            "id": 7, "name": "Spice Route", "cuisine": "Indian", "price": 15, "rating": 4.5,
            "area": "Westlands", "diet": "Vegetarian", "ambience": "Casual",
            "open_hours": {"Breakfast": None, "Lunch": (12, 15), "Dinner": (18, 22)},
            "busy_hours": [13, 19, 20],
            "popular_days": ["Friday", "Saturday", "Sunday"],
            "avg_prep_time": 28
        },
    ]
    return pd.DataFrame(data)

@st.cache_data
def load_user_history():
    user_history = [
        {"restaurant_id": 1, "timestamp": "2025-10-15 13:30:00", "day": "Wednesday"},
        {"restaurant_id": 3, "timestamp": "2025-10-16 08:15:00", "day": "Thursday"},
        {"restaurant_id": 6, "timestamp": "2025-10-17 07:45:00", "day": "Friday"},
        {"restaurant_id": 4, "timestamp": "2025-10-18 19:00:00", "day": "Saturday"},
        {"restaurant_id": 2, "timestamp": "2025-10-19 20:30:00", "day": "Sunday"},
        {"restaurant_id": 1, "timestamp": "2025-10-20 12:45:00", "day": "Monday"},
        {"restaurant_id": 3, "timestamp": "2025-10-21 12:00:00", "day": "Tuesday"},
    ]
    df = pd.DataFrame(user_history)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

# --------------------------
# 2. Time Analysis Functions
# --------------------------
def get_current_meal_time(hour=None):
    if hour is None:
        hour = datetime.now().hour
    if 6 <= hour < 11:
        return "Breakfast"
    elif 11 <= hour < 16:
        return "Lunch"
    elif 16 <= hour < 23:
        return "Dinner"
    else:
        return "Closed"

def get_user_time_preferences(history_df, restaurants):
    if history_df.empty:
        return {
            'favorite_cuisines': [],
            'favorite_days': [],
            'avg_visit_hour': None,
            'recently_visited': []
        }
    
    history_df = history_df.copy()
    history_df['hour'] = history_df['timestamp'].dt.hour
    history_df['meal_time'] = history_df['hour'].apply(get_current_meal_time)
    
    history_with_restaurants = history_df.merge(
        restaurants[['id', 'cuisine']], 
        left_on='restaurant_id', 
        right_on='id',
        how='left'
    )
    
    preferences = {
        'favorite_cuisines': history_with_restaurants['cuisine'].value_counts().head(3).index.tolist(),
        'favorite_meal_time': history_df['meal_time'].mode()[0] if len(history_df) > 0 else None,
        'favorite_days': history_df['day'].value_counts().head(3).index.tolist(),
        'avg_visit_hour': history_df['hour'].mean(),
        'recently_visited': history_df.tail(3)['restaurant_id'].tolist()
    }
    
    return preferences

def calculate_temporal_score(row, current_hour, current_day, user_prefs, avoid_busy, quick_meal):
    score = 0
    meal_time = get_current_meal_time(current_hour)
    
    hours = row['open_hours'].get(meal_time)
    if hours is None:
        return -100
    
    open_start, open_end = hours
    if not (open_start <= current_hour < open_end):
        return -100
    
    if row['cuisine'] in user_prefs['favorite_cuisines']:
        score += 3
    
    if user_prefs['favorite_meal_time'] == meal_time:
        score += 1.5
    
    if current_day in row['popular_days']:
        score += 1.5
    
    is_busy = current_hour in row['busy_hours']
    if avoid_busy and is_busy:
        score -= 2
    elif not avoid_busy and is_busy:
        score += 0.5
    else:
        score += 1
    
    if user_prefs['avg_visit_hour']:
        hour_diff = abs(current_hour - user_prefs['avg_visit_hour'])
        if hour_diff <= 1:
            score += 2
        elif hour_diff <= 2:
            score += 1
    
    if quick_meal and row['avg_prep_time'] <= 15:
        score += 2
    elif not quick_meal and row['avg_prep_time'] >= 25:
        score += 1
    
    if row['id'] in user_prefs['recently_visited']:
        score -= 2
    
    is_weekend = current_day in ['Saturday', 'Sunday']
    weekend_popular = any(d in ['Saturday', 'Sunday'] for d in row['popular_days'])
    if is_weekend and weekend_popular:
        score += 1
    
    time_until_close = open_end - current_hour
    if time_until_close <= 1:
        score -= 3
    elif time_until_close >= 3:
        score += 0.5
    
    return score

def score_restaurant(row, max_price, min_rating, cuisines, areas,
                     diet_pref, ambience_pref, current_hour, current_day,
                     user_prefs, avoid_busy, quick_meal):
    
    if row['price'] > max_price or row['rating'] < min_rating:
        return -1
    if cuisines and row['cuisine'] not in cuisines:
        return -1
    if areas and row['area'] not in areas:
        return -1
    if diet_pref != "None" and row['diet'] != diet_pref:
        return -1
    if ambience_pref != "Any" and row['ambience'] != ambience_pref:
        return -1
    
    score = row['rating'] * 3
    score -= 0.2 * row['price']
    
    if row['diet'] == diet_pref and diet_pref != "None":
        score += 1.5
    if row['ambience'] == ambience_pref and ambience_pref != "Any":
        score += 1.5
    
    temporal_score = calculate_temporal_score(
        row, current_hour, current_day, user_prefs, avoid_busy, quick_meal
    )
    
    if temporal_score == -100:
        return -1
    
    score += temporal_score
    
    return score

# --------------------------
# 3. Main App
# --------------------------
def main():
    st.title("🕐 Time-Based Restaurant Recommender")
    st.markdown("*Get personalized recommendations based on time, day, and your dining patterns*")
    st.divider()
    
    # Load data
    restaurants = load_restaurant_data()
    user_history_df = load_user_history()
    
    # Sidebar for filters
    st.sidebar.header("⏰ When?")
    current_hour = st.sidebar.slider("Time (hour)", 6, 23, datetime.now().hour)
    current_day = st.sidebar.selectbox(
        "Day",
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        index=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"].index(datetime.now().strftime("%A"))
    )
    
    st.sidebar.header("💰 Budget & Quality")
    max_price = st.sidebar.slider("Max Price ($)", 5, 50, 20)
    min_rating = st.sidebar.slider("Min Rating", 0.0, 5.0, 4.0, 0.1)
    
    st.sidebar.header("🍽️ Preferences")
    cuisine_options = ['All'] + sorted(restaurants["cuisine"].unique().tolist())
    selected_cuisines = st.sidebar.multiselect("Cuisines", cuisine_options, default=['All'])
    
    area_options = ['All'] + sorted(restaurants["area"].unique().tolist())
    selected_areas = st.sidebar.multiselect("Areas", area_options, default=['All'])
    
    diet_pref = st.sidebar.selectbox("Diet", ["None", "Vegetarian", "Vegan"])
    ambience_pref = st.sidebar.selectbox("Ambience", ["Any", "Casual", "Romantic"])
    
    st.sidebar.header("⚙️ Options")
    avoid_busy = st.sidebar.checkbox("Avoid busy hours", value=True)
    quick_meal = st.sidebar.checkbox("Quick meal (< 15 min)", value=False)
    
    # Get recommendations button
    if st.sidebar.button("🍽️ Get Recommendations", type="primary", use_container_width=True):
        meal_time = get_current_meal_time(current_hour)
        user_prefs = get_user_time_preferences(user_history_df, restaurants)
        
        # Handle "All" selection
        cuisines_filter = None if 'All' in selected_cuisines else selected_cuisines
        areas_filter = None if 'All' in selected_areas else selected_areas
        
        # Display current context
        st.header(f"⏰ {current_hour}:00 ({meal_time}) | 📅 {current_day}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("👤 Your Preferences")
            if user_prefs['favorite_cuisines']:
                st.write(f"**Favorite cuisines:** {', '.join(user_prefs['favorite_cuisines'])}")
            else:
                st.write("**Favorite cuisines:** None yet")
            
            if user_prefs['favorite_meal_time']:
                st.write(f"**Favorite meal time:** {user_prefs['favorite_meal_time']}")
            
            if user_prefs['avg_visit_hour']:
                st.write(f"**Typical dining hour:** {user_prefs['avg_visit_hour']:.0f}:00")
            
            st.write(f"**Recently visited:** {len(user_prefs['recently_visited'])} places")
        
        # Calculate scores
        restaurants_copy = restaurants.copy()
        restaurants_copy["score"] = restaurants_copy.apply(
            lambda row: score_restaurant(
                row, max_price, min_rating, cuisines_filter, areas_filter,
                diet_pref, ambience_pref, current_hour, current_day,
                user_prefs, avoid_busy, quick_meal
            ),
            axis=1,
        )
        
        recs = (
            restaurants_copy[restaurants_copy.score > 0]
            .sort_values("score", ascending=False)
            .reset_index(drop=True)
        )
        
        st.divider()
        
        if recs.empty:
            st.warning("⚠️ No restaurants match your criteria or are open now.")
            st.info("💡 Try adjusting the time, increasing max price, or selecting different cuisines/areas")
        else:
            st.success(f"✅ TOP RECOMMENDATIONS FOR {meal_time.upper()}")
            
            for idx, row in recs.head(5).iterrows():
                with st.container():
                    col1, col2, col3 = st.columns([3, 2, 1])
                    
                    with col1:
                        st.markdown(f"### {idx+1}. 🍽️ {row['name']}")
                        st.markdown(f"**{row['cuisine']}** | 📍 {row['area']}")
                        
                        hours = row['open_hours'][meal_time]
                        is_busy = current_hour in row['busy_hours']
                        busy_text = "🔴 BUSY NOW" if is_busy else "🟢 Not busy"
                        st.markdown(f"🕐 Open: {hours[0]}:00 - {hours[1]}:00 | {busy_text}")
                        st.markdown(f"⏱️ Prep time: ~{row['avg_prep_time']} min")
                    
                    with col2:
                        st.metric("Rating", f"{row['rating']}/5 ⭐")
                        st.metric("Price", f"${row['price']}")
                    
                    with col3:
                        st.metric("Match Score", f"{row['score']:.2f}")
                    
                    # Special notes
                    notes = []
                    if row['id'] in user_prefs['recently_visited']:
                        notes.append("⚠️ Recently visited")
                    if row['cuisine'] in user_prefs['favorite_cuisines']:
                        notes.append("⭐ One of your favorites!")
                    
                    if notes:
                        st.info(" | ".join(notes))
                    
                    st.divider()

if __name__ == "__main__":
    main()