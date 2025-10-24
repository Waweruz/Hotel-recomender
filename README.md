# 🍽️ Time-Based Restaurant Recommender

A smart restaurant recommendation system that suggests dining options based on:
- Current time and day
- Your dining patterns and preferences
- Restaurant busy hours
- Meal preparation time
- Budget and dietary requirements

## Features

- ⏰ **Time-aware recommendations** - Get suggestions based on what's open now
- 📊 **Personalized scoring** - Based on your historical preferences
- 🔴 **Busy hour tracking** - Avoid (or find) crowded times
- ⚡ **Quick meal option** - Filter for fast service
- 🌱 **Dietary filters** - Vegetarian, Vegan options
- 💰 **Budget control** - Set your price range

## Live Demo

[View the live app](YOUR_STREAMLIT_URL_HERE)

## Local Installation

```bash
# Clone the repository
git clone https://github.com/YOUR-USERNAME/restaurant-recommender.git
cd restaurant-recommender

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run streamlit_app.py
```

## Technologies Used

- **Streamlit** - Web framework
- **Pandas** - Data manipulation
- **NumPy** - Numerical operations

## How It Works

The app uses a sophisticated scoring algorithm that considers:
1. Basic filters (price, rating, cuisine, area)
2. Time-based factors (opening hours, busy times)
3. User preferences (favorite cuisines, typical dining times)
4. Contextual factors (weekday/weekend, meal type)

## Contributing

Feel free to fork this project and submit pull requests!

## License

MIT License