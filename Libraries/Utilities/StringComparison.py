def compare_strings_alphanum(s1, s2) -> bool:
    clean_1 = "".join(char for char in s1 if char.isalnum())
    clean_2 = "".join(char for char in s2 if char.isalnum())
    return clean_1.strip().lower() == clean_2.strip().lower()