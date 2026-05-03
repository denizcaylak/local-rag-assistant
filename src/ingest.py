import wikipedia
import json
import time
import argparse
from pathlib import Path
from src.config import PEOPLE_DATA_DIR, PLACES_DATA_DIR

PEOPLE = [
    "Albert Einstein", "Marie Curie", "Leonardo da Vinci", "William Shakespeare", 
    "Ada Lovelace", "Nikola Tesla", "Lionel Messi", "Cristiano Ronaldo", 
    "Taylor Swift", "Frida Kahlo", "Isaac Newton", "Galileo Galilei", 
    "Michael Jackson", "Serena Williams", "Mahatma Gandhi", "Nelson Mandela", 
    "Martin Luther King Jr.", "Mustafa Kemal Atatürk", "Elvis Presley", "Winston Churchill"
]

PLACES = [
    "Eiffel Tower", "Great Wall of China", "Taj Mahal", "Grand Canyon", 
    "Machu Picchu", "Colosseum", "Hagia Sophia", "Statue of Liberty", 
    "Pyramids of Giza", "Mount Everest", "Stonehenge", "Sydney Opera House", 
    "Big Ben", "Petra", "Chichen Itza", "Burj Khalifa", "Mount Fuji", 
    "Acropolis of Athens", "Niagara Falls", "Victoria Falls"
]

def fetch_and_save(entities, category, output_dir):
    for entity in entities:
        file_path = output_dir / f"{entity.replace(' ', '_')}.json"
        
        if file_path.exists():
            print(f"Skipping {entity}, already exists.")
            continue
            
        print(f"Fetching {entity}...")
        try:
            results = wikipedia.search(entity)
            if not results:
                print(f"No search results for {entity}")
                continue
            
            page_title = results[0]
            page = wikipedia.page(page_title, auto_suggest=False)
            data = {
                "title": page.title,
                "category": category,
                "content": page.content,
                "url": page.url
            }
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            time.sleep(0.5)
        except wikipedia.exceptions.DisambiguationError as e:
            try:
                page = wikipedia.page(e.options[0], auto_suggest=False)
                data = {
                    "title": page.title,
                    "category": category,
                    "content": page.content,
                    "url": page.url
                }
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception as inner_e:
                print(f"Failed disambiguation for {entity}: {inner_e}")
        except Exception as e:
            print(f"Error fetching {entity}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest Wikipedia data for the local RAG system.")
    parser.add_argument("--add_person", type=str, help="Add a specific person to the database.")
    parser.add_argument("--add_place", type=str, help="Add a specific place to the database.")
    args = parser.parse_args()

    if args.add_person:
        print(f"Adding new person: {args.add_person}")
        fetch_and_save([args.add_person], "person", PEOPLE_DATA_DIR)
    elif args.add_place:
        print(f"Adding new place: {args.add_place}")
        fetch_and_save([args.add_place], "place", PLACES_DATA_DIR)
    else:
        print("Starting Wikipedia Data Ingestion...")
        fetch_and_save(PEOPLE, "person", PEOPLE_DATA_DIR)
        fetch_and_save(PLACES, "place", PLACES_DATA_DIR)
    print("Ingestion complete.")
