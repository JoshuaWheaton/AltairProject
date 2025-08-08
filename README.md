# Altair Code Exam - Country Info Fetcher

## Description

This script fetches information (currency, capital, alternate spellings) for three countries inputed by the user using the [RESTCountries API](https://restcountries.com/), and exports the results to a CSV file.

## Requirements

- Python 3.9+
- aiohttp

Install dependencies with:

`pip install -r requirements.txt`

## Questions

### What was the most difficult part?

For me the most difficult part was definitely working with asyncio. I had never worked with the library before, so there was a slight learning curve. More specifically, saving and using the results of asynchronous tasks. I had initially used asyncio.gather(), which allowed easier accessing task results, but when doing research I found that asyncio.TaskGroup is now the more recommended method, so switching to task groups took a little adapting.

Another thing that while small, did briefly trip me up was when outputting to csv text using non-english alphabet such as Cryllic, I would run into an error. It turned out to be a simple fix (UTF-8 encoding), but I was quite confused for a moment.

### What would you improve if you had more time?

The number one thing to improve would be country matching. That is, if a user input is incomplete and doesn't properly match a country name, the API returns all matching countries. The code simply picks the first one returned by the endpoint. While this is logged, this can result in the program returning information for a country that was not the one the user wanted. There are several way this could be addressed: repromting the user, providing the user a list to choose from, or implementing my own logic for guessing which name the user most likely meant. 

### What trade-offs did you make?

One notable trade-off was how I chose to handle errors. In the current code, if there is an error of some kind, while it does log, it does not re-prompt the user. It still writes to the CSV file, using 'N/A' where data is unavailable. This simplifies program flow but limits ability to recover from user errors.

Another trade-off is getting user input as part of the program in the terminal, as opposed to a command line argument when running the script. For the purposes of the coding test, I felt this way would be best, but if this code were meant to be part of an automated pipeline, command line arguments would be easier to integrate.