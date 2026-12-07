*** Settings ***
Library  Browser

*** Variables ***
${SERVER}     localhost:5001
${DELAY}      500ms
${HOME_URL}   http://${SERVER}
${RESET_URL}  http://${SERVER}/reset_db
${BROWSER}    chromium
${HEADLESS}   false

*** Keywords ***
Open And Configure Browser
    IF  $HEADLESS == 'true'
        New Browser  browser=${BROWSER}  headless=True
    ELSE
        New Browser  browser=${BROWSER}  headless=False  slowMo=${DELAY}
    END
    New Context
    New Page  about:blank

Reset Database
    Go To  ${RESET_URL}

Try To Add Source
    [Arguments]    ${type}    ${citation_key}    &{fields}
    Go To  ${HOME_URL}/new_source?type=${type}
    Fill Text  [name="citation_key"]  ${citation_key}
    FOR  ${name}  ${value}  IN  &{fields}
        Fill Text  [name="${name}"]  ${value}
    END
    Click  form[method="post"] button

Add Source
    [Arguments]    ${type}    ${citation_key}    &{fields}
    Try To Add Source  ${type}  ${citation_key}  &{fields}
    # A saved source redirects home. Fails here if the form was not accepted.
    Get Url  ==  ${HOME_URL}/

Search Sources
    [Arguments]    ${query}
    Go To  ${HOME_URL}
    Fill Text  id=search-query  ${query}
    Click  button >> text=Search

Search Sources By
    [Arguments]    ${field}    ${value}
    Search Sources  ${field}:"${value}"

Try To Add Tag
    [Arguments]    ${citation_key}    ${tag}
    Search Sources By  citation_key  ${citation_key}
    Click  button:has-text("Add Tag")
    Fill Text  dialog[open] input[name="tag"]  ${tag}
    Click  dialog[open] button >> text=Add

Add Tag
    [Arguments]    ${citation_key}    ${tag}
    Try To Add Tag  ${citation_key}  ${tag}
    Get Text  .flash-success  *=  Tag '${tag}' added

Add Tricky Book
    Add Source  book  oberg500
    ...  author=Åsa Öberg and Seán O'Brien
    ...  title=Tips & Tricks: 100% C# for $5 in snake_case
    ...  publisher=Allen & Unwin
    ...  year=-500

BibTeX Should Contain Tricky Book
    [Arguments]    ${bibtex}
    Should Contain  ${bibtex}  @book{oberg500,
    Should Contain  ${bibtex}  author = {Åsa Öberg and Seán O'Brien}
    Should Contain  ${bibtex}  title = {Tips \\& Tricks: 100\\% C\\# for \\$5 in snake\\_case}
    Should Contain  ${bibtex}  publisher = {Allen \\& Unwin}
    Should Contain  ${bibtex}  year = {-500}
