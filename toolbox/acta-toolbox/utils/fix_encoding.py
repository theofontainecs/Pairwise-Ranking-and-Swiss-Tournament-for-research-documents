def fix_encoding(text):
    # fix accent errors among other things
    try:
        return text.encode('latin1').decode('utf-8')
    except UnicodeEncodeError:
        return text
