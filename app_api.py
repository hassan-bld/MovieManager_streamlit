import requests

BASE_URL = 'https://moviesapi.ir/api/v1/movies'
# ========================================
def get_movie_info(movie_id):
    try:
        url = f'{BASE_URL}/{movie_id}'
        response = requests.get(url, verify=False)
        
        if response.status_code == 404:
            return 'ERROR'
        elif response.status_code != 200:
            return 'ERROR'
        
        data = response.json()
        imdb_rate = data.get('imdb_rating', 'N/A')
        title = data.get('title', 'Unknown')
        year = data.get('year', 'N/A')
        
        return {
            'title': title,
            'imdb_rate': imdb_rate,
            'year': year,
            'id': movie_id
        }
    except Exception as e:
        print(f'Error in get_movie_info: {e}')
        return 'ERROR'
# ========================================
def get_movie_info_by_name(movie_name):
    try:
        parameters = {'q': movie_name}
        response = requests.get(BASE_URL, params=parameters)
        
        if response.status_code != 200:
            return 'ERROR'
        
        data = response.json()
        
        if not data.get('data') or len(data['data']) == 0:
            return 'ERROR'
        
        first_movie = data['data'][0]
        
        return {
            'title': first_movie.get('title', 'Unknown'),
            'imdb_rating': first_movie.get('imdb_rating', 'N/A'),
            'genres': first_movie.get('genres', []),
            'year': first_movie.get('year', 'N/A'),
            'country': first_movie.get('country', 'N/A')
        }
    except Exception as e:
        print(f'Error in get_movie_info_by_name: {e}')
        return 'ERROR'

# ========================================
if __name__ == "__main__":
    result = get_movie_info_by_name("The Departed")
    print("Search by name:", result)
    
    result = get_movie_info('10')
    print("Search by ID:", result)