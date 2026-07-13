import streamlit as st
import app_api
import app_db
from time import sleep

# ==========
app_db.init_db()

# ==========
st.set_page_config(page_title='Movie Manager', page_icon='🎬', layout='wide')
st.title('🎬 Movie Manager - Streamlit Project')

# ==================== Sidebar for main menu ====================
menu = st.sidebar.selectbox(
    '📋 Main Menu',
    ('🔍 Search Movie from API', 
     '📚 My Movie List', 
     '➕ Insert Movie Manually',
     '✏️ Update/Delete Movie')
)

# ==================== Search movie from API and save to database ====================
if menu == '🔍 Search Movie from API':
    st.subheader('🔍 Search Movie from API and Save to Database')
    
    col1, col2 = st.columns(2)
    
    with col1:
        search_by = st.radio('Search by:', ('Movie Title', 'Movie ID'))
        
        if search_by == 'Movie Title':
            movie_name = st.text_input('Enter movie title: ')
            if st.button('🔍 Search', key='search_name'):
                if movie_name:
                    with st.spinner('Searching...'):
                        result = app_api.get_movie_info_by_name(movie_name)
                        if result == 'ERROR':
                            st.error('❌ Movie not found!')
                        else:
                            st.session_state['search_result'] = result
                            st.session_state['search_type'] = 'name'
                else:
                    st.warning('Please Enter a movie name!')
        
        else:  # Search by ID
            movie_id = st.text_input('Enter movie ID: ')
            if st.button('🔍 Search', key='search_id'):
                if movie_id:
                    with st.spinner('Searching...'):
                        result = app_api.get_movie_info(movie_id)
                        if result == 'ERROR':
                            st.error('❌ Movie not found!')
                        else:
                            st.session_state['search_result'] = result
                            st.session_state['search_type'] = 'id'
                else:
                    st.warning('Please Enter a movie ID!')
    
    # Display Search Result
    if 'search_result' in st.session_state:
        with col2:
            result = st.session_state['search_result']
            st.success('✅ Movie Found!')
            st.write(f"**🎬 Title:** {result['title']}")
            
            if st.session_state['search_type'] == 'name':
                st.write(f"**⭐ IMDb Rate:** {result['imdb_rating']}")
                st.write(f"**🎭 Genres:** {', '.join(result['genres'])}")
                st.write(f"**📅 Year:** {result['year']}")
                st.write(f"**🌍 Country:** {result['country']}")
                imdb_rate = result['imdb_rating']
                title = result['title']
            else:  # Search by id
                st.write(f"**⭐ IMDb Rate:** {result['imdb_rate']}")
                st.write(f"**📅 Year:** {result['year']}")
                imdb_rate = result['imdb_rate']
                title = result['title']
            
            # Save to database button
            if st.button('💾 Save to My Movies', type='primary'):
                # Checking if existing movie
                all_movies = app_db.select_all_records()
                existing = any(movie[1].lower() == title.lower() for movie in all_movies)
                
                if existing:
                    st.warning('⚠️ This movie already exists in your database!')
                else:
                    save_result = app_db.insert_record(title, float(imdb_rate))
                    if 'ERROR' in save_result:
                        st.error(f"❌ {save_result}")
                    else:
                        st.success(f"✅ {save_result}")
                        # Clear search results after saving
                        del st.session_state['search_result']

# ==================== My Movie List ====================
elif menu == '📚 My Movie List':
    st.subheader('📚 My Movie Collection')
    
    all_movies = app_db.select_all_records()
    
    if not all_movies:
        st.info('📭 No movies in your database. Search and add some movies!')
    else:
        st.write(f"**Total Movies:** {len(all_movies)}")
        
        # Display Movies
        for movie in all_movies:
            with st.container():
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(f"**🎬 {movie[1]}**")
                with col2:
                    st.write(f"⭐ {movie[2]}")
                with col3:
                    if st.button('🗑️ Delete', key=f"del_{movie[0]}"):
                        if app_db.delete_record_by_id(movie[0]):
                            st.success(f"✅ '{movie[1]}' deleted successfully!")
                            st.rerun()

# ==================== Insert Movie ====================
elif menu == '➕ Insert Movie Manually':
    st.subheader('➕ Add New Movie Manually')
    
    with st.form('insert_form'):
        col1, col2 = st.columns(2)
        
        with col1:
            movie_title = st.text_input('Movie Title:')
        
        with col2:
            movie_rate = st.number_input('IMDB Rate (0-10):', 
                                        min_value=0.0, 
                                        max_value=10.0, 
                                        step=0.1,
                                        format='%.1f')
            
        submitted = st.form_submit_button('💾 Save to Database', type='primary')
        
        if submitted:
            if movie_title and movie_rate:
                # Checking if existing movie
                all_movies = app_db.select_all_records()
                existing = any(movie[1].lower() == movie_title.lower() for movie in all_movies)
                
                if existing:
                    st.warning('⚠️ This movie already exists!')
                else:
                    result = app_db.insert_record(movie_title, movie_rate)
                    if "ERROR" in result:
                        st.error(f"❌ {result}")
                    else:
                        st.success(f"✅ {result}")
            else:
                st.warning('⚠️ Please fill all fields')

# ==================== Update/Delete Movie ====================
elif menu == '✏️ Update/Delete Movie':
    st.subheader('✏️ Update or Delete Movie')
    
    all_movies = app_db.select_all_records()
    
    if not all_movies:
        st.info('📭 No movies in your database.')
    else:
        # Select movie to edit
        movie_options = {f"{movie[1]} (⭐ {movie[2]})": movie[0] for movie in all_movies}
        selected_movie = st.selectbox('Select movie to edit:', list(movie_options.keys()))
        
        if selected_movie:
            movie_id = movie_options[selected_movie]
            current_movie = app_db.select_record_by_id(movie_id)
            
            if current_movie:
                st.write(f"**Current Title:** {current_movie[1]}")
                
                # Edit form
                with st.form('edit_form'):
                    new_rate = st.slider('New IMDB Rate:', 
                                              min_value=0.0, 
                                              max_value=10.0, 
                                              value=current_movie[2],
                                              step=0.1,
                                              format='%.1f')
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.form_submit_button('💾 Update Rate', type='primary'):
                            if app_db.update_record(movie_id, new_rate):
                                st.success(f"✅ Rate updated successfully!")
                                sleep(1.5)
                                st.rerun()
                            else:
                                st.error('❌ Update failed!')
                    
                    with col2:
                        if st.form_submit_button('🗑️ Delete Movie', type='secondary'):
                            if app_db.delete_record_by_id(movie_id):
                                st.success(f"✅ Movie deleted successfully!")
                                sleep(1.5)
                                st.rerun()
                            else:
                                st.error('❌ Delete failed!')

# Sidebar caption
st.sidebar.divider()
st.sidebar.caption('Made with 💚 using Streamlit', text_alignment='center')