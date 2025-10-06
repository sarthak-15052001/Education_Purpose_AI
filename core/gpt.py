# import os
# import pandas as pd
# from dotenv import load_dotenv
# from langchain.chains import LLMChain
# from langchain.prompts import PromptTemplate
# from langchain_groq import ChatGroq
# import json
# import re
# from multiprocessing import Pool
# from functools import partial


# # Load environment variables
# load_dotenv()
# groq_api_key = os.getenv("GROQ_API_KEY")

# if not groq_api_key:
#     raise ValueError("GROQ_API_KEY not found. Please add it to your .env file.")

# # Load dataset
# file_path = r"/home/sarthak/Documents/Education_Purpose_AI/udemy_courses_dataset.csv"
# df = pd.read_csv(file_path)

# # Check for required columns including price
# if not {"course_title", "url", "price"}.issubset(df.columns):
#     raise ValueError("Dataset must contain 'course_title', 'url', and 'price' columns")

# # Keep useful columns
# courses_df = df[["course_title", "url", "price"]].dropna()

# # Clean price column
# def clean_price(p):
#     try:
#         # Remove currency symbols and convert to integer
#         price_str = str(p).replace("Rs", "").replace("₹", "").replace(",", "").strip()
#         return int(price_str)
#     except:
#         return None

# courses_df["price"] = courses_df["price"].apply(clean_price)
# courses_df = courses_df.dropna(subset=["price"])

# # Use complete dataset instead of limiting to 100
# print(f"Loaded {len(courses_df)} courses from dataset")

# # Setup LLM
# llm = ChatGroq(
#     groq_api_key=groq_api_key,
#     model="llama-3.1-8b-instant",
#     temperature=0
# )

# template = """
# You are a course recommender for ONLINE COURSES ONLY. You must be very strict about what qualifies as a course-related query.

# User Query: {user_input}

# Available Courses:
# {courses}

# STRICT INSTRUCTIONS:
# 1. ONLY recommend courses if the user is asking about:
#    - Programming languages (Python, Java, JavaScript, etc.)
#    - Technology skills (Web development, Data Science, Machine Learning, etc.)
#    - Professional skills (Digital Marketing, Graphic Design, etc.)
#    - Academic subjects that can be taught online (Mathematics, Physics, etc.)
#    - Software tools (Excel, Photoshop, etc.)
#    - Physical objects (piano, guitar, car, etc.)

# 2. DO NOT recommend courses if the user asks about:
#    - Non-educational items (food, clothes, etc.)
#    - Services unrelated to learning
#    - Anything that cannot be taught through online courses

# 3. If the query is NOT about learning/education/courses, respond EXACTLY with: "No relevant courses found."

# 4. If the query IS about learning but no matching courses exist, respond EXACTLY with: "No relevant courses found."

# 5. If courses match, return in this format:
#    COURSE: [Course Title] | PRICE: Rs [Price] | URL: [Course URL]

# 6. If a price limit is mentioned (e.g., "under 2000 rs"), prioritize courses under that price.
# 7. Return maximum 10 best matching courses.

# Examples of INVALID queries (should return "No relevant courses found."):
# - "piano"
# - "buy a car"
# - "restaurant near me"
# - "weather today"

# Examples of VALID queries:
# - "python course"
# - "learn web development"
# - "digital marketing under 2000 rs"
# """

# prompt = PromptTemplate(
#     input_variables=["user_input", "courses"],
#     template=template
# )

# chain = LLMChain(llm=llm, prompt=prompt)

# def filter_courses_by_query(query: str, chunk_df: pd.DataFrame) -> pd.DataFrame:
#     """Filter courses based on query keywords in a chunk of data."""
#     query_lower = query.lower()
    
#     # Extract keywords from query
#     keywords = []
    
#     # Programming languages
#     prog_langs = ['python', 'java', 'javascript', 'js', 'html', 'css', 'php', 'c++', 'c#', 'ruby', 'go', 'rust', 'swift']
#     # Technologies
#     tech_keywords = ['react', 'angular', 'vue', 'node', 'django', 'flask', 'spring', 'laravel']
#     # Domains
#     domain_keywords = ['web', 'mobile', 'data', 'machine learning', 'ai', 'artificial intelligence', 'blockchain', 'cybersecurity']
#     # Skills
#     skill_keywords = ['marketing', 'design', 'photoshop', 'excel', 'powerpoint', 'sql', 'database']
    
#     all_keywords = prog_langs + tech_keywords + domain_keywords + skill_keywords
    
#     for keyword in all_keywords:
#         if keyword in query_lower:
#             keywords.append(keyword)
    
#     # If no specific keywords found, use general terms
#     if not keywords:
#         general_terms = ['course', 'learn', 'tutorial', 'training', 'development', 'programming']
#         for term in general_terms:
#             if term in query_lower:
#                 keywords.append(term)
    
#     if not keywords:
#         return chunk_df  # Return all if no keywords found
    
#     # Filter courses based on keywords
#     mask = chunk_df['course_title'].str.lower().str.contains('|'.join(keywords), na=False)
#     return chunk_df[mask]

# def process_chunk(args):
#     """Process a chunk of courses with the given query."""
#     chunk_df, user_query = args
    
#     # Filter courses in this chunk
#     filtered_chunk = filter_courses_by_query(user_query, chunk_df)
    
#     return filtered_chunk

# def is_course_related_query(query: str) -> bool:
#     """Check if the query is related to courses/learning."""
#     query_lower = query.lower()
    
#     # Course-related keywords
#     course_keywords = [
#         'course', 'learn', 'tutorial', 'training', 'study', 'education',
#         'programming', 'coding', 'development', 'design', 'marketing',
#         'python', 'java', 'javascript', 'html', 'css', 'react', 'node',
#         'data science', 'machine learning', 'ai', 'artificial intelligence',
#         'web development', 'mobile development', 'app development',
#         'digital marketing', 'seo', 'social media', 'content writing',
#         'graphic design', 'ui/ux', 'photoshop', 'illustrator',
#         'excel', 'powerpoint', 'word', 'office', 'sql', 'database',
#         'cybersecurity', 'networking', 'cloud computing', 'aws', 'azure',
#         'mathematics', 'physics', 'chemistry', 'biology', 'english',
#         'business', 'finance', 'accounting', 'management', 'paino', 'guitar',
#         'violin', 'drum', 'instrument' 
#     ]
    
#     # Non-course keywords (things that are definitely not courses)
#     non_course_keywords = [
#         'piano', 'guitar', 'violin', 'drum', 'instrument',
#         'car', 'bike', 'vehicle', 'transport',
#         'food', 'restaurant', 'recipe', 'cooking',
#         'clothes', 'fashion', 'shopping',
#         'weather', 'news', 'sports', 'movie', 'music',
#         'doctor', 'hospital', 'medicine',
#         'travel', 'hotel', 'flight'
#     ]
    
#     # Check for non-course keywords first
#     for keyword in non_course_keywords:
#         if keyword in query_lower:
#             return False
    
#     # Check for course-related keywords
#     for keyword in course_keywords:
#         if keyword in query_lower:
#             return True
    
#     # If no clear indicators, be conservative and return False
#     return False

# def recommend_courses(user_query: str) -> str:
#     """Run recommendation chain for user query using complete dataset with multiprocessing."""
    
#     # First check if the query is course-related
#     if not is_course_related_query(user_query):
#         return "No relevant courses found."
    
#     # Split dataset into chunks for parallel processing
#     chunk_size = 1000  # Process 1000 courses per chunk
#     chunks = [courses_df[i:i+chunk_size] for i in range(0, len(courses_df), chunk_size)]
    
#     # Prepare arguments for multiprocessing
#     chunk_args = [(chunk, user_query) for chunk in chunks]
    
#     # Use multiprocessing to filter courses in parallel
#     with Pool() as pool:
#         filtered_chunks = pool.map(process_chunk, chunk_args)
    
#     # Combine all filtered results
#     filtered_courses = pd.concat(filtered_chunks, ignore_index=True)
    
#     # If we have too many results, prioritize by price if price limit is mentioned
#     if len(filtered_courses) > 50:
#         # Check if user mentioned price limit
#         price_match = re.search(r'under\s+(\d+)', user_query.lower())
#         if price_match:
#             price_limit = int(price_match.group(1))
#             price_filtered = filtered_courses[filtered_courses['price'] <= price_limit]
#             if len(price_filtered) > 0:
#                 filtered_courses = price_filtered.head(50)
#             else:
#                 filtered_courses = filtered_courses.head(50)
#         else:
#             # Sort by price (ascending) and take top 50
#             filtered_courses = filtered_courses.sort_values('price').head(50)
    
#     if len(filtered_courses) == 0:
#         return "No relevant courses found."
    
#     # Prepare course list for LLM
#     course_list_str = "\n".join(
#         f"- {row['course_title']} | Rs {row['price']} | {row['url']}"
#         for _, row in filtered_courses.iterrows()
#     )

#     result = chain.run({
#         "user_input": user_query,
#         "courses": course_list_str
#     })
#     return result

# def parse_recommendations(recommendations_text: str) -> list:
#     """Parse LLM response into structured course data with price."""
#     courses = []
    
#     if "No relevant courses found" in recommendations_text:
#         return courses
    
#     lines = recommendations_text.strip().split('\n')
    
#     for line in lines:
#         line = line.strip()
        
#         # Skip empty lines
#         if not line:
#             continue
        
#         # Look for the COURSE: ... | PRICE: ... | URL: ... format
#         if line.startswith("COURSE:") and "| PRICE:" in line and "| URL:" in line:
#             parts = line.split(" | ")
#             if len(parts) >= 3:
#                 title = parts[0].replace("COURSE:", "").strip()
#                 price = parts[1].replace("PRICE:", "").strip()
#                 url = parts[2].replace("URL:", "").strip()
                
#                 # Clean up title - remove any trailing pipe symbols or numbers
#                 title = re.sub(r'\s*\|\s*[\d\.]+\s*\|\s*$', '', title).strip()
                
#                 courses.append({"title": title, "price": price, "url": url})
        
#         # Look for the format: - Title | Rs Price | URL
#         elif line.startswith("- ") and "Rs" in line and "http" in line:
#             # Remove the leading "- "
#             content = line[2:].strip()
            
#             # Split by | to get parts
#             parts = content.split(" | ")
            
#             if len(parts) >= 3:
#                 title = parts[0].strip()
#                 price_part = parts[1].strip()
#                 url = parts[2].strip()
                
#                 # Extract price from price_part
#                 price_match = re.search(r'Rs\s*(\d+)', price_part)
#                 price = f"Rs {price_match.group(1)}" if price_match else price_part
                
#                 courses.append({"title": title, "price": price, "url": url})
            
#             else:
#                 # Fallback: try to extract URL and price from the line
#                 url_match = re.search(r'https?://[^\s]+', content)
#                 price_match = re.search(r'Rs\s*(\d+)', content)
                
#                 if url_match and price_match:
#                     url = url_match.group()
#                     price = f"Rs {price_match.group(1)}"
                    
#                     # Extract title by removing URL and price
#                     title = content.replace(url, "").strip()
#                     title = re.sub(r'Rs\s*\d+', '', title).strip()
#                     title = re.sub(r'\|\s*$', '', title).strip()  # Remove trailing pipe
#                     title = re.sub(r'^\|\s*', '', title).strip()  # Remove leading pipe
                    
#                     if title:
#                         courses.append({"title": title, "price": price, "url": url})
        
#         # Another pattern: Look for any line with URL
#         elif "http" in line and not line.startswith("COURSE:"):
#             url_match = re.search(r'https?://[^\s]+', line)
#             price_match = re.search(r'Rs\s*(\d+)', line)
            
#             if url_match:
#                 url = url_match.group()
#                 price = f"Rs {price_match.group(1)}" if price_match else "Price not available"
                
#                 # Extract title by removing URL and price
#                 title = line.replace(url, "").strip()
#                 if price_match:
#                     title = re.sub(r'Rs\s*\d+', '', title).strip()
                
#                 # Clean up title - remove leading/trailing symbols and numbers
#                 title = re.sub(r'^[\d\.\-\*\s\|]+', '', title).strip()
#                 title = re.sub(r'\s*\|\s*[\d\.]+\s*\|\s*$', '', title).strip()
#                 title = re.sub(r'\s*\|\s*$', '', title).strip()
                
#                 if title and len(title) > 3:  # Ensure title is meaningful
#                     courses.append({"title": title, "price": price, "url": url})
    
#     # Remove duplicates based on URL
#     seen_urls = set()
#     unique_courses = []
#     for course in courses:
#         if course["url"] not in seen_urls:
#             seen_urls.add(course["url"])
#             unique_courses.append(course)
    
#     return unique_courses




import os
import pandas as pd
from dotenv import load_dotenv
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_groq import ChatGroq
import json
import re
from multiprocessing import Pool


# Load environment variables
load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError("GROQ_API_KEY not found.")

# Load dataset
file_path = r"C:\Users\sarth\Downloads\Education_Purpose_AI\udemy_courses_dataset.csv"
df = pd.read_csv(file_path)

# Check for required columns including price
if not {"course_title", "url", "price"}.issubset(df.columns):
    raise ValueError("Dataset must contain 'course_title', 'url', and 'price' columns")

# Keep useful columns
courses_df = df[["course_title", "url", "price"]].dropna()

# Clean price column
def clean_price(p):
    try:
        # Remove currency symbols and convert to integer
        price_str = str(p).replace("Rs", "").replace("₹", "").replace(",", "").strip()
        return int(price_str)
    except:
        return None

courses_df["price"] = courses_df["price"].apply(clean_price)
courses_df = courses_df.dropna(subset=["price"])

# Use complete dataset instead of limiting to 100
print(f"Loaded {len(courses_df)} courses from dataset")

# Setup LLM
llm = ChatGroq(
    groq_api_key=groq_api_key,
    model="llama-3.1-8b-instant",
    temperature=0
)

template = """
You are a course recommender for ONLINE COURSES ONLY. You must be very strict about what qualifies as a course-related query.

User Query: {user_input}

Available Courses:
{courses}

STRICT INSTRUCTIONS:
1. ONLY recommend courses if the user is asking about:
   - Programming languages (Python, Java, JavaScript, etc.)
   - Technology skills (Web development, Data Science, Machine Learning, etc.)
   - Professional skills (Digital Marketing, Graphic Design, etc.)
   - Academic subjects that can be taught online (Mathematics, Physics, etc.)
   - Software tools (Excel, Photoshop, etc.)
   - Learning instruments (piano, guitar, etc.)

2. DO NOT recommend courses if the user asks about:
   - Non-educational items (food, clothes, etc.)
   - Services unrelated to learning
   - Anything that cannot be taught through online courses

3. If the query is NOT about learning/education/courses, respond EXACTLY with: "No relevant courses found."

4. If the query IS about learning but no matching courses exist, respond EXACTLY with: "No relevant courses found."

5. If courses match, return in this format:
   COURSE: [Course Title] | PRICE: Rs [Price] | URL: [Course URL]

6. If a price limit is mentioned (e.g., "under 2000 rs"), prioritize courses under that price.
7. Return maximum 10 best matching courses.

Examples of INVALID queries (should return "No relevant courses found."):
- "buy a car"
- "restaurant near me"
- "weather today"

Examples of VALID queries:
- "python course"
- "learn web development"
- "digital marketing under 2000 rs"
- "learn piano"
"""

prompt = PromptTemplate(
    input_variables=["user_input", "courses"],
    template=template
)

chain = LLMChain(llm=llm, prompt=prompt)

def filter_courses_by_query(query: str, chunk_df: pd.DataFrame) -> pd.DataFrame:
    """Filter courses based on query keywords in a chunk of data."""
    query_lower = query.lower()
    
    # Extract keywords from query
    keywords = []
    
    # Programming languages
    prog_langs = ['python', 'java', 'javascript', 'js', 'html', 'css', 'php', 'c++', 'c#', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'typescript']
    # Technologies
    tech_keywords = ['react', 'angular', 'vue', 'node', 'django', 'flask', 'spring', 'laravel', 'docker', 'kubernetes']
    # Domains
    domain_keywords = ['web', 'mobile', 'data', 'machine learning', 'ai', 'artificial intelligence', 'blockchain', 'cybersecurity', 'cloud', 'devops']
    # Skills
    skill_keywords = ['marketing', 'design', 'photoshop', 'excel', 'powerpoint', 'sql', 'database', 'seo', 'analytics']
    # Instruments and creative
    creative_keywords = ['piano', 'guitar', 'violin', 'drum', 'music', 'drawing', 'painting', 'photography', 'video editing']
    
    all_keywords = prog_langs + tech_keywords + domain_keywords + skill_keywords + creative_keywords
    
    for keyword in all_keywords:
        if keyword in query_lower:
            keywords.append(keyword)
    
    # If no specific keywords found, use general terms
    if not keywords:
        general_terms = ['course', 'learn', 'tutorial', 'training', 'development', 'programming']
        for term in general_terms:
            if term in query_lower:
                keywords.append(term)
    
    if not keywords:
        return chunk_df  # Return all if no keywords found
    
    # Filter courses based on keywords
    mask = chunk_df['course_title'].str.lower().str.contains('|'.join(keywords), na=False)
    return chunk_df[mask]

def process_chunk(args):
    """Process a chunk of courses with the given query."""
    chunk_df, user_query = args
    
    # Filter courses in this chunk
    filtered_chunk = filter_courses_by_query(user_query, chunk_df)
    
    return filtered_chunk

def recommend_courses(user_query: str) -> str:
    """Run recommendation chain for user query using complete dataset with multiprocessing."""
    
    # Split dataset into chunks for parallel processing
    chunk_size = 1000 
    chunks = [courses_df[i:i+chunk_size] for i in range(0, len(courses_df), chunk_size)]
    
    # Prepare arguments for multiprocessing
    chunk_args = [(chunk, user_query) for chunk in chunks]
    
    # Use multiprocessing to filter courses in parallel
    with Pool() as pool:
        filtered_chunks = pool.map(process_chunk, chunk_args)
    
    # Combine all filtered results
    filtered_courses = pd.concat(filtered_chunks, ignore_index=True)
    
    # If no courses are found after filtering, return immediately
    if filtered_courses.empty:
        return "No relevant courses found."
    
    # If we have too many results, prioritize by price if price limit is mentioned
    if len(filtered_courses) > 50:
        # Check if user mentioned price limit
        price_match = re.search(r'under\s+(\d+)', user_query.lower())
        if price_match:
            price_limit = int(price_match.group(1))
            price_filtered = filtered_courses[filtered_courses['price'] <= price_limit]
            if len(price_filtered) > 0:
                filtered_courses = price_filtered.head(50)
            else:
                filtered_courses = filtered_courses.head(50)
        else:
            # Sort by price (ascending) and take top 50
            filtered_courses = filtered_courses.sort_values('price').head(50)
    
    if len(filtered_courses) == 0:
        return "No relevant courses found."
    
    # Prepare course list for LLM
    course_list_str = "\n".join(
        f"- {row['course_title']} | Rs {row['price']} | {row['url']}"
        for _, row in filtered_courses.iterrows()
    )

    result = chain.run({
        "user_input": user_query,
        "courses": course_list_str
    })
    return result

def parse_recommendations(recommendations_text: str) -> list:
    """Parse LLM response into structured course data with price."""
    courses = []
    
    if "No relevant courses found" in recommendations_text:
        return courses
    
    lines = recommendations_text.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        
        # Skip empty lines
        if not line:
            continue
        
        # Look for the COURSE: ... | PRICE: ... | URL: ... format
        if line.startswith("COURSE:") and "| PRICE:" in line and "| URL:" in line:
            parts = line.split(" | ")
            if len(parts) >= 3:
                title = parts[0].replace("COURSE:", "").strip()
                price = parts[1].replace("PRICE:", "").strip()
                url = parts[2].replace("URL:", "").strip()
                
                # Clean up title - remove any trailing pipe symbols or numbers
                title = re.sub(r'\s*\|\s*[\d\.]+\s*\|\s*$', '', title).strip()
                
                courses.append({"title": title, "price": price, "url": url})
        
        # Look for the format: - Title | Rs Price | URL
        elif line.startswith("- ") and "Rs" in line and "http" in line:
            # Remove the leading "- "
            content = line[2:].strip()
            
            # Split by | to get parts
            parts = content.split(" | ")
            
            if len(parts) >= 3:
                title = parts[0].strip()
                price_part = parts[1].strip()
                url = parts[2].strip()
                
                # Extract price from price_part
                price_match = re.search(r'Rs\s*(\d+)', price_part)
                price = f"Rs {price_match.group(1)}" if price_match else price_part
                
                courses.append({"title": title, "price": price, "url": url})
            
            else:
                # Fallback: try to extract URL and price from the line
                url_match = re.search(r'https?://[^\s]+', content)
                price_match = re.search(r'Rs\s*(\d+)', content)
                
                if url_match and price_match:
                    url = url_match.group()
                    price = f"Rs {price_match.group(1)}"
                    
                    # Extract title by removing URL and price
                    title = content.replace(url, "").strip()
                    title = re.sub(r'Rs\s*\d+', '', title).strip()
                    title = re.sub(r'\|\s*$', '', title).strip()  # Remove trailing pipe
                    title = re.sub(r'^\|\s*', '', title).strip()  # Remove leading pipe
                    
                    if title:
                        courses.append({"title": title, "price": price, "url": url})
        
        # Another pattern: Look for any line with URL
        elif "http" in line and not line.startswith("COURSE:"):
            url_match = re.search(r'https?://[^\s]+', line)
            price_match = re.search(r'Rs\s*(\d+)', line)
            
            if url_match:
                url = url_match.group()
                price = f"Rs {price_match.group(1)}" if price_match else "Price not available"
                
                # Extract title by removing URL and price
                title = line.replace(url, "").strip()
                if price_match:
                    title = re.sub(r'Rs\s*\d+', '', title).strip()
                
                # Clean up title - remove leading/trailing symbols and numbers
                title = re.sub(r'^[\d\.\-\*\s\|]+', '', title).strip()
                title = re.sub(r'\s*\|\s*[\d\.]+\s*\|\s*$', '', title).strip()
                title = re.sub(r'\s*\|\s*$', '', title).strip()
                
                if title and len(title) > 3:  # Ensure title is meaningful
                    courses.append({"title": title, "price": price, "url": url})
    
    # Remove duplicates based on URL
    seen_urls = set()
    unique_courses = []
    for course in courses:
        if course["url"] not in seen_urls:
            seen_urls.add(course["url"])
            unique_courses.append(course)
    
    return unique_courses