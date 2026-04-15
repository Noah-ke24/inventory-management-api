Inventory Management API

This project is a simple but practical inventory management system built with Flask. It was designed for a small retail business to keep track of products, update stock, and enrich product details using an external data source.

What This Project Does
Provides a REST API to manage inventory (create, read, update, delete)
Connects to the OpenFoodFacts API to fetch real product information using a barcode or name
Includes a command-line interface (CLI) so users can interact with the system without needing a browser
Comes with unit tests to ensure everything works as expected
Getting Started
1. Set up your environment

Create and activate a virtual environment:

python -m venv .venv
.venv\Scripts\activate

2. Install dependencies

pip install -r requirements.txt

3. Run the API

Start the Flask server:

python app.py


After starting the API, you can interact with it using the CLI.

View all inventory items
python cli.py list
View a single item
python cli.py show 1
Add a new product
python cli.py add "New Product" 123456789012 --brand "Brand" --quantity 10 --price 4.99
Update an existing item
python cli.py update 1 --quantity 20 --price 5.49
Delete an item
python cli.py delete 1
Fetch product details (from OpenFoodFacts)
python cli.py fetch --barcode 123456789012

This will pull real product data (like name, brand, ingredients) and display it in your terminal.

To make sure everything is working correctly:

pytest

The tests cover:

API endpoints
External API integration 
CLI functionality

How It Works

The Flask API handles all inventory operations
The CLI sends requests to the API (like a real client)
The system uses the OpenFoodFacts API to enrich product data
Tests use mocking to avoid real API calls and keep things fast


Inventory is stored in memory (not a database), so data resets when the app restarts
External API calls are handled safely with error checking
Designed to simulate a rbackend system in a simple way

This project demonstrates:

REST API development with Flask
Integration with external APIs
CLI application design
Unit testing with pytest

Author
Noah Kemboi 
 github repo: https://github.com/Noah-ke24/inventory-management-api

