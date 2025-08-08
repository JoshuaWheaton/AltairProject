# Import necessary libraries
import aiohttp
import asyncio
import csv
import logging


# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


# Constants
# Easily accessible so they can be easily changed
API_BASE_URL = "https://restcountries.com/v3.1/name/"
API_FIELDS = "?fields=name,capital,currencies,altSpellings"
CSV_FILENAME = "countries.csv"
NUM_COUNTRIES = 3


# Takes input returned from the API endpoints and extracts the needed information for the csv file
# Returns dictionary with filtered/formatted data
def extractData(data):
    # Handles if data returned in an unexpected manner (for errors)
    if not data or not isinstance(data, list):
        return {"name": "N/A", "capital": "N/A", "currency": "N/A", "alt_spellings": "N/A"}

    # Extracts each piece of data needed from the json
    country = data[0]
    name = country.get('name', {}).get('common', 'N/A')
    capital_list = country.get('capital', ['N/A'])
    # Special logging for capitals because in testing I found some countries (special districts) don't have capitals
    if not capital_list:
        logging.warning(f"No capital found for country: {name}")
        capital = "N/A"
    else: capital = capital_list[0]
    currency = next(iter(country.get('currencies', {}).values()), {}).get('name', 'N/A')
    alt_spellings_list = country.get('altSpellings', [])
    alt_spellings = ", ".join(alt_spellings_list) if alt_spellings_list else "N/A"

    return {
        "country_name": name,
        "currency": currency,
        "capital": capital,
        "alt_spellings": alt_spellings
        
    }


# Takes input of country name (from user) and http session and makes get request from the endpoint
# Passes endpoint result to extractData() function to be cleansed
# Returns result extractData()
async def getData(session, country):
    # Build the api url
    api_url = f"{API_BASE_URL}{country}{API_FIELDS}"

    try:
        async with session.get(api_url) as response:
            # Catch errors returned from the API and handle appropiately
            if response.status != 200:
                logging.warning(f"API error for '{country}': Status {response.status}")
                return {"country_name": country, "currency": "N/A", "capital": "N/A", "alt_spellings": "N/A"}
            
            # If no errors, pass json response to extractData() function
            data = await response.json()
                # Checks for multiple returned countries
            if len(data) > 1:
                logging.info(f"Multiple results returned for '{country}', choosing {data[0].get('name', {}).get('common', 'N/A')}")        
            return extractData(data)
    # Catch networking errors
    except aiohttp.ClientError as e:
        logging.error(f"Network error for '{country}': {e}")
        return {"country_name": country, "currency": "N/A", "capital": "N/A", "alt_spellings": "N/A"}


# Takes an input of a dictionary with the information of a country and writes the values to a csv file
# Returns nothing
def outputData(data):
    with open(CSV_FILENAME,'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(data[0].result().keys())
        for country in data:
            w.writerow(country.result().values())

    logging.info(f"Data written to {CSV_FILENAME}")


# The main async function
# Gets country names from user, makes async http requests, parse results, and print to csv file
async def main():
    logging.info("Program started")

    # Get user inputs
    # Using an array and for loop allows easy changing for number of countries
    countries = []
    for i in range(NUM_COUNTRIES):
        country = input(f"Enter country #{i+1}: ")
        
        # Check for empty input
        if country == "":
            logging.warning("No input received. Defaulting to 'N/A'")
            country = "N/A"

        countries.append(country)
        
    # Create requests
    async with aiohttp.ClientSession() as session:
        async with asyncio.TaskGroup() as tg:
            # Create task list to get results later
            tasks = []
            for country in countries:
                tasks.append(tg.create_task(getData(session, country)))
    
        # Send results to csv file
        outputData(tasks)


    logging.info("Program finished")

# Run the program
asyncio.run(main())
