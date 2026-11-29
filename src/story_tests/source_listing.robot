*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
Message is shown when there are no sources
    Go To  ${HOME_URL}
    Get Text  body  *=  No sources available.
    
Added book is shown in the source listing
    Add Source  book  martin08
    ...  author=Robert C. Martin
    ...  title=Clean Code
    ...  publisher=Prentice Hall
    ...  year=2008
    ${references}=  Get Text  .references
    Should Contain  ${references}  martin08
    Should Contain  ${references}  book
    Should Contain  ${references}  Robert C. Martin
    Should Contain  ${references}  Clean Code
    Should Contain  ${references}  Prentice Hall
    Should Contain  ${references}  2008
