*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
Book form can be opened from the home page
    Go To  ${HOME_URL}
    Click  text=Add source
    Select Options By  id=source_type  label  Book
    Click  text=Continue
    Get Title  ==  Add book
    Get Text  h2  ==  Add book

Return home after adding a book
    Add Source  book  martin08
    ...  author=Robert C. Martin
    ...  title=Clean Code
    ...  publisher=Prentice Hall
    ...  year=2008
    Get Url  ==  ${HOME_URL}/
    