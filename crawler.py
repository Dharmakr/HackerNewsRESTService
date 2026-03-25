import requests
from bs4 import BeautifulSoup
from database import SessionLocal, ArticleDB

def crawl_hacker_news():
    print("Fetching public data from Hacker News...")
    response = requests.get("https://news.ycombinator.com/")
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Find article titles and links
    titles = soup.find_all("span", class_="titleline")
    
    db = SessionLocal()
    
    # Clear old data for a fresh crawl
    db.query(ArticleDB).delete()
    
    count = 0
    for item in titles:
        link_tag = item.find("a")
        if link_tag:
            title = link_tag.text
            link = link_tag.get("href")
            
            # Save to SQLite
            new_article = ArticleDB(title=title, link=link)
            db.add(new_article)
            count += 1

    db.commit()
    db.close()
    print(f"Successfully crawled and saved {count} articles to the database.")

if __name__ == "__main__":
    crawl_hacker_news()