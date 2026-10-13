from collections import Counter
from pathlib import Path
import json
import math
import random
import re
import shutil

def add_known_words():
    language = get_language()

    # try to open the Known Words list for the language choice, if it fails, create a new Known Words list for that language
    try:
        known_words = load_known_words(language)
    except FileNotFoundError:
        known_words = []

    # prompt user for words to add to the Known Words list, standardize input, and write the updated list to file
    print_subheader('KNOWN WORDS')
    add_words_str = input('    What words would you like to add to the list? Separate the words only with spaces.\n\n>>  ').lower().strip()
    add_words = [add_words_str.split()]
    known_words = extend_list(known_words, add_words)

    # try to copy the existing Known Words list to a backup file, if it fails, print a message that the Known Words list is being created, then write the updated Known Words list to file
    copy_words_list("known_words", language)
    save_words_list("known_words", known_words, language)

def add_ignored_words():
    try:
        ignore_words = load_ignore_words()
    except FileNotFoundError:
        ignore_words = []

    add_words_str = input('\nWhat words would you like to add to the list? Separate the words only with spaces.\n\n>> ').lower().strip()
    add_words = [add_words_str.split()]
    ignore_words = extend_list(ignore_words, add_words)

    copy_ignored_list()
    save_ignored_list(ignore_words)

def analyze_transcript(text, stop_words, known_words, ignore_words):
    words = re.findall(r"\b\w+(?:'\w+)*\b", text, flags=re.UNICODE)
    lines = text.split("\n")
    counts = Counter(words)

    n = 0
    results = []

    for word, count in counts.most_common():
        if word.isdigit():
            continue
        elif word not in stop_words and word not in known_words and word not in ignore_words:

            example_line = ""
            for line in lines:
                if word in line:
                    example_line = line
                    break  # optional improvement

            n += 1
            results.append((n, word, count, example_line))

    return results, counts

def choose_media(media_paths, language):
    while True:
        print_subheader('SELECT MEDIA TYPE')
        for number, file in enumerate(media_paths, start=1):
            print(f'    {number}:  {file.name.capitalize()}')
        print('    B:  Back to language selection')
        user_media_choice = input(f'\n>>  ').strip()
        if user_media_choice == 'b':
            return user_media_choice
        try:
            choice = int(user_media_choice)
            if not 1 <= choice <= len(media_paths):
                print_error('Please select a listed type of media')
                pause()
                continue
        except ValueError:
            print_error('Please print a valid number')
            pause()
            continue
        chosen_media = media_paths[choice - 1]
        print_subheader('CONFIRM')
        confirm_media = input(f'    Studying {chosen_media.name} in {language.capitalize()}.\n    Continue? (Y/N)\n\n>>  ').lower().strip()
        if confirm_media == 'y':
            return chosen_media
        elif confirm_media == 'n':
            continue
        else:
            print_error('Invalid input. Please enter the number associated with your choice, followed by "Y" or "N" to confirm.')
            pause()

def choose_transcript(transcript_paths):
    #Set parameters for pagination
    page = 0
    page_size = 10
    pages = math.ceil(len(transcript_paths) / page_size)

    #Loop for transcript selection
    while True:

        #Get current page and parameters
        page_start = page * page_size
        page_end = page_start + page_size

        #Print current page
        print_subheader('SELECT TRANSCRIPT')
        number_width = len(str(len(transcript_paths)))
        for number, transcript in enumerate(transcript_paths[page_start:page_end], start=page_start + 1):
            metadata = load_metadata(transcript)
            print(f'    {number:>{number_width}}:  {metadata["artist"]} - {metadata["title"]}')

        #Print navigation options
        print('\n' + '-' * 60)
        print(f'    {"N":>{number_width}}:  Next page')
        print(f'    {"P":>{number_width}}:  Previous page')
        print(f'    {"B":>{number_width}}:  Back')
        print(f'\n    Page {page + 1} / {pages}')

        user_transcript_choice = input(f'\n    Please enter the number of the transcript you would like to select.\n    Or enter "R" for a random transcript.\n\n>>  ').lower().strip()

        if user_transcript_choice == 'r':
            chosen_transcript = random.choice(transcript_paths)
            metadata = load_metadata(chosen_transcript)

        #Allow for page navigation, but only within page range
        elif user_transcript_choice == 'n':
            if page < pages - 1:
                page += 1
            else:
                print_error('You are already on the last page')
                pause()
            continue
        elif user_transcript_choice == 'p':
            if page > 0:
                page -= 1
            else:
                print_error('You are already on the first page')
                pause()
            continue

        elif user_transcript_choice == 'b':
            return
        else:
            try:
                choice = int(user_transcript_choice)
                if choice == 0:
                    return
                elif not 1<= choice <= len(transcript_paths):
                    print_error('Invalid entry. Please select a listed transcript.')
                    continue
                chosen_transcript = transcript_paths[choice - 1]
            except ValueError:
                print_error('Please enter a valid number.')
                continue

        metadata = load_metadata(chosen_transcript)
        confirm_transcript = input(f"""
    Studying: {metadata["title"]}
    Artist: {metadata["artist"]}

    Estimated difficulty: {metadata["difficulty"]}/10 ({metadata["difficulty_tier"]})
    Length: {metadata["total_word_count"]} words
    Vocabulary: {metadata["unique_word_count"]} words
        
    Continue? (Y/N)

>>  """).lower().strip()
        if confirm_transcript == 'y':
            return chosen_transcript
        elif confirm_transcript == 'n':
            continue
        else:
            print_error('Invalid entry. Please enter the number of the chosen transcript')
            pause()

def copy_ignored_list():
    try:
        shutil.copy(f'filters/ignore_words/ignore_words_global.txt',
                    f'filters/ignore_words/ignore_words_global_backup.txt')
        print(f'\n  Creating a backup of your ignored words list.')
    except:
        print(f'  Creating ignore_words_global.txt')

def copy_words_list(words_list, language):
    try:
        shutil.copy(f'filters/{words_list}/{words_list}_{language}.txt',
                    f'filters/{words_list}/backups/{words_list}_{language}_backup.txt')
        print(f'\n  Creating backup of {words_list}_{language}.txt')
    except:
        print(f'Creating {words_list}_{language}.txt')

def extend_list(word_list, words):
    for word in words:
        if word in word_list:
            continue
    word_list.extend(word)
    word_list.sort()
    return word_list

def generate_id(artist_name, transcript_title):
    artist_id = "".join(word.lower() for word in re.findall(
        r"\b\w+(?:'\w+)*\b",
        artist_name,
        flags=re.UNICODE
    ))
    title_id = "".join(word.lower() for word in re.findall(
        r"\b\w+(?:'\w+)*\b",
        transcript_title,
        flags=re.UNICODE
    ))
    transcript_id = f"{artist_id}_{title_id}"
    return transcript_id

def get_language():
    while True:
        print_subheader('SELECT LANGUAGE')
        for number, language in supported_languages.items():
            print(f'    {number}:  {language.capitalize()}')
        print('    B:  Back to main menu')
        language_choice = input('\n>>  ').lower().strip()
        if language_choice in supported_languages:
            language_validated = supported_languages[language_choice]
            return language_validated
        elif language_choice == 'b':
            return language_choice
        else:
            print_error('Invalid response. Please enter the number associated with your choice.')
            pause()
            continue
    
def get_media_type(language):
    while True:
        media_paths = list_media_type(language)
        if len(media_paths) == 0:
            print_error('Error, folder not found, or no transcripts found in folder. Please try again.')
            continue
        else:
            chosen_media = choose_media(media_paths, language)
            if chosen_media == 0:
                return chosen_media
            return chosen_media    

def get_transcript_request():   
    while True:
        language = get_language()
        if language == 'b':
            return language, language
        chosen_media = get_media_type(language)
        if chosen_media == 'b':
            continue
        transcript_paths = list_transcripts(language, chosen_media)
        if len(transcript_paths) == 0:
            print_error('Error, folder not found, or no transcripts found in folder. Please try again.')
            continue
        else:
            chosen_transcript = choose_transcript(transcript_paths)
            if chosen_transcript == None:
                continue
            return chosen_transcript, language


def get_transcript_text():
    print(f'\nCopy and paste the transcript text below.')
    print(f'Type "---END---" on a line by itself when finished.\n')

    lines = []

    while True:
        line = input()
        if line == "---END---":
            break
        lines.append(line)

    text_import = "\n".join(lines)
    return text_import

def import_transcript():
    while True:
        language_import = get_language()
        if language_import == 'b':
            return
        media_import_path = get_media_type(language_import)
        if media_import_path == 'b':
            continue
        else:
            media_import = media_import_path.name
            break

    print_subheader('IMPORT TRANSCRIPT')
    title_import = input(f'    What is the title of the transcript?\n\n>>  ').lower().strip()
    print_subheader('IMPORT TRANSCRIPT')
    artist_import = input(f'    What is the name of the artist or creator?\n\n>>  ').lower().strip()
    id_import = generate_id(artist_import, title_import)
    print_subheader('IMPORT TRANSCRIPT')
    text_import = get_transcript_text()
    
    stop_words = []
    known_words = []
    ignore_words = []

    resutls, counts = analyze_transcript(text_import, stop_words, known_words, ignore_words)
    total_word_count_import = sum(counts.values())
    unique_word_count_import = len(counts)

    folder = (
        Path("transcripts")
        / language_import
        / media_import
        / id_import
    )
    print(media_import)
    print(folder)

    metadata = {
    "id": id_import,
    "artist": artist_import.title(),
    "title": title_import.title(),
    "language": language_import,
    "media_type": media_import,
    "difficulty": None,
    "difficulty_tier": None,
    "total_word_count": total_word_count_import,
    "unique_word_count": unique_word_count_import
    }
    
    metadata_file = folder / "meta.json"

    while True:
        print_subheader('CONFIRM')
        import_confirmation = input(f"""        Import {metadata['title']}?
    
        By          :  {metadata['artist']}
        Unique words:  {metadata['unique_word_count']}
        Total words :  {metadata['total_word_count']}

        Continue? (Y/N)

    >> """).lower().strip()

        if import_confirmation == 'n':
            print('Cancelling import ...')
            return
        elif import_confirmation =='y':
            folder.mkdir(parents=True, exist_ok=False)

            transcript_file = folder / "transcript.txt"

            transcript_file.write_text(
                text_import,
                encoding="utf-8"
            )
            with metadata_file.open("w", encoding="utf-8") as file:
                json.dump(
                    metadata,
                    file,
                    indent=4,
                    ensure_ascii=False
                )
            print(f'\nImported {metadata['title']} by {metadata['artist']}.')
            pause()
            break
        else:
            print_error('Please enter "Y" or "N" to confirm the import')
            pause()
            continue

def list_media_type(language):
    folder = Path("transcripts") / language
    media_paths = list(folder.iterdir())
    media_paths.sort(key=lambda path: path.name)
    return media_paths

def list_transcripts(language, chosen_media):
    transcript_paths = list(chosen_media.iterdir())
    transcript_paths = [
        path for path in transcript_paths
        if path.is_dir()
    ]
    transcript_paths.sort(key=lambda path: path.name)
    return transcript_paths

def load_ignore_words():
    try:
        with open(f'filters/ignore_words/ignore_words_global.txt', 'r', encoding='utf-8') as f:
            ignore_words = [line.strip().lower()
                            for line in f if line.strip()]
        return ignore_words
    except FileNotFoundError:
        raise

def load_known_words(language):
    try:
        with open(f'filters/known_words/known_words_{language}.txt', 'r', encoding='utf-8') as f:
            known_words = [line.strip().lower()
                            for line in f if line.strip()]
        return known_words
    except FileNotFoundError:
        raise

def load_metadata(transcript):
    with open(transcript / 'meta.json', 'r', encoding="utf-8") as file:
        metadata = json.load(file)
    return metadata

def load_stop_words(language):
    try:
        with open(f'filters/stop_words/stop_words_{language}.txt', 'r', encoding='utf-8') as f:
            stop_words = [line.strip().lower()
                            for line in f if line.strip()]
        return stop_words
    except FileNotFoundError:
        raise

def load_transcript(filepath):
    try:
        with open(filepath / "transcript.txt", 'r', encoding='utf-8') as file:
            text = file.read().lower()
        return text
    except FileNotFoundError:
        raise

def mine_transcript():
    while True:
        chosen_transcript, language = get_transcript_request()
        if chosen_transcript == 'b':
            return
        try:
            text = load_transcript(chosen_transcript)
            break
        except FileNotFoundError:
            print('\nError, file not found, try again.')

    while True:
        continue_choice = -1
        stop_words = []

        # try to open the stop words list for the language choice, if it fails, prompt user to continue or return to main menu
        try:
            stop_words = load_stop_words(language)
            break
        except FileNotFoundError:
            print(
                '\nWARNING: No Stop Words list was found in that language choice. Continue?')
            continue_choice = input(
                '"Y" = Continue, "N" = Main Menu, "R" = Re-try\n>> ').lower().strip()
            if continue_choice == 'n':
                break
            elif continue_choice == 'y':
                break

    # loop to get a valid response from the user regarding whether or not to use a Known Words filter, including option to quit to main menu

    while True:
        filter_list = input(
            '\n    Would you like to use a "Known Words" filter? (Y/N)\n\n>>  ').lower().strip()
        if filter_list == 'y':

            # try to open the Known Words list for the language choice, if it fails, prompt user to continue without a Known Words list, try again, or return to main menu
            try:
                known_words = load_known_words(language)
                break
            except FileNotFoundError:
                print('\nError, File not found, try again.')
            
        elif filter_list == 'n':
            known_words = []
            break
        elif filter_list == 'quit':
            break
        else:
            print('Invalid input. Please respond with "y", "n", or "quit".')
        if filter_list == 'quit':
            continue

    ignore_words = load_ignore_words()

    # process the text to isolate words, count them, and print a filtered list of words with their counts
    results, counts = analyze_transcript(text, stop_words, known_words, ignore_words)

    lines_choice = input(f'\n    Would you like to display an example sentence? (Y/N)\n\n>>  ').lower().strip()

    number_width = len(str(len(results)))
    page = 0
    page_size = 10
    pages = math.ceil(len(results) / page_size)

    while True:
        page_start = page * page_size
        page_end = page_start + page_size
 
        print_subheader('Vocabulary list (filtered):')
        print(f'You have identified {len(results)} study words out of {len(counts)} total unique words! ({1 - (len(results) / len(counts)):.1%} known)')
        print('\n' + '-' * 60 + '\n')

        if lines_choice == 'y':
            for n, word, count, example_line in results[page_start:page_end]:
                print(f'    {n:>{number_width}}: {word} - {count} | {example_line}')
        elif lines_choice == 'n':
            for n, word, count, example_line in results[page_start:page_end]:
                print(f'    {n:>{number_width}}: {word} - {count}')
        else:
            print_error('Please enter either "Y" or "N".')
            pause()

        #Print navigation options
        print('\n' + '-' * 60)
        print(f'    {"N":>{number_width}}:  Next page')
        print(f'    {"P":>{number_width}}:  Previous page')
        print(f'    {"B":>{number_width}}:  Back')
        print(f'\n    Page {page + 1} / {pages}')

        nav_choice = input('\n  >>  ').lower().strip()

        if nav_choice == 'n':
            if page < pages - 1:
                page += 1
            else:
                print_error('You are already on the last page')
                pause()
        elif nav_choice == 'p':
            if page > 0:
                page -= 1
            else:
                print_error('You are already on the first page')
                pause()
        elif nav_choice == 'b':
            return
        else:
            print_error('Invalid choice. Please select a valid choice')
            pause()

def pause():
    input('\nPress ENTER to continue...')

def print_error(message):
    print(f'\n[ERROR] {message}')

def print_header(title, width=60):
    print('\n' + '=' * width)
    print(title.center(width))
    print('=' * width)
    print()

def print_subheader(title, width=60):
    print('\n' + '-' * width)
    print(title.center(width))
    print('-' * width)
    print()

def save_ignored_list(ignore_words):
    with open(f'filters/ignore_words/ignore_words_global.txt', 'w', encoding='utf-8') as f:
        for word in ignore_words:
            f.write(f'{word}\n')
    print(f'  The list is now {len(ignore_words)} words long.')
    pause()

def save_words_list(list_name, words_list, language):
    with open(f'filters/{list_name}/{list_name}_{language}.txt', 'w', encoding='utf-8') as f:
        for word in words_list:
            f.write(f'{word}\n')
    print(f'  The list is now {len(words_list)} words long.')
    pause()

debug_menu = {
    '1': ('Import word count', )
}

menu_commands = {
    '1': ('Mine vocabulary', mine_transcript),
    '2': ('Add known words', add_known_words),
    '3': ('Add ignored words', add_ignored_words),
    '4': ('Import transcript', import_transcript),
    '5': ('Exit', exit)
}

supported_languages = {
    '1': 'spanish',
    '2': 'russian' 
}

# get user action choice
choice = None

while True:
    print_header('VOCAB MINER')
    print(f'What would you like to do?\n')
    number_width = len(str(len(menu_commands.items())))
    for number, (label, function) in menu_commands.items():
        print(f'    {number:>{number_width}}:  {label}')
    choice = input('\n>>  ')

    if choice in menu_commands:
        menu_commands[choice][1]()

# for testing / debugging
    elif choice == '0':
        text_import = get_transcript_text()
    
        stop_words = []
        known_words = []
        ignore_words = []

        resutls, counts = analyze_transcript(text_import, stop_words, known_words, ignore_words)
        total_word_count_import = sum(counts.values())
        unique_word_count_import = len(counts)

        print(f'Total word count: {total_word_count_import}')
        print(f'Unique word count: {unique_word_count_import}')
        pause()

# handle invalid user input
    else:
        print_error('Invalid input. Please enter the number associated with your choice.')
        pause()
