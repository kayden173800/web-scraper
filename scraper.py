import urllib.request
import urllib.error
import csv

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

URL = "https://quotes.toscrape.com"

def get_page(url):
    """fetch HTML from website"""
    try:
        with urllib.request.urlopen(url) as response:
            if response.status != 200:
                print("Failed to retrieve the page.")
                return None
            return response.read().decode('utf-8')
    except (urllib.error.HTTPError, urllib.error.URLError):
        print("Failed to retrieve the page.")
        return None

def parse_quotes(html):
    """parse HTML and extract quotes"""
    if BeautifulSoup:
        soup = BeautifulSoup(html, 'html.parser')
        quotes = []
        for quote in soup.find_all('div', class_='quote'):
            text = quote.find('span', class_='text').get_text()
            author = quote.find('small', class_='author').get_text()
            quotes.append({'text': text, 'author': author})
        return quotes

    from html.parser import HTMLParser

    class QuoteHTMLParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.quotes = []
            self.current = {}
            self.in_quote = False
            self.current_field = None

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == 'div' and attrs.get('class') == 'quote':
                self.in_quote = True
                self.current = {}
            elif self.in_quote and tag == 'span' and attrs.get('class') == 'text':
                self.current_field = 'text'
            elif self.in_quote and tag == 'small' and attrs.get('class') == 'author':
                self.current_field = 'author'

        def handle_endtag(self, tag):
            if tag == 'div' and self.in_quote:
                if self.current:
                    self.quotes.append(self.current)
                self.in_quote = False
                self.current_field = None
            elif tag in ('span', 'small'):
                self.current_field = None

        def handle_data(self, data):
            if self.in_quote and self.current_field and data.strip():
                self.current[self.current_field] = self.current.get(self.current_field, '') + data.strip()

    parser = QuoteHTMLParser()
    parser.feed(html)
    return parser.quotes


def save_to_csv(quotes, filename):
    """save quotes to a CSV file"""
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['text', 'author']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for quote in quotes:
            writer.writerow(quote)

def main():
    html = get_page(URL)
    
    if html:
        quotes = parse_quotes(html)
        save_to_csv(quotes, 'quotes.csv')
        print(f"Saved {len(quotes)} quotes to quotes.csv")

if __name__ == "__main__":
    main()