*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
DOI can be imported from the home page
    [Tags]  story70
    Go To  ${HOME_URL}
    Click  text=Add by DOI
    Get Element States  dialog#add_doi_dialog  contains  visible
    Fill Text  dialog#add_doi_dialog input[name="doi"]  10.1007/978-0-387-69002-5
    Click  dialog#add_doi_dialog button:has-text("Add")

    Get Url  ==  ${HOME_URL}/import_doi
    Get Title  ==  Add book
    Get Text  h2  ==  Add book
    Get Text  .flash-success  ==  DOI imported successfully.
    ${form_action}=  Get Attribute  form[method="post"]  action
    Should Be Equal  ${form_action}  /create_source/book
    ${citation_key}=  Get Property  form[method="post"] [name="citation_key"]  value
    Should Be Equal  ${citation_key}  ${EMPTY}
    ${author}=  Get Property  form[method="post"] [name="author"]  value
    Should Be Equal  ${author}  ${EMPTY}
    Fill Text  form[method="post"] [name="author"]  DOI import test author
    ${title}=  Get Property  form[method="post"] [name="title"]  value
    Should Be Equal  ${title}  Physical Properties of Polymers Handbook
    ${publisher}=  Get Property  form[method="post"] [name="publisher"]  value
    Should Be Equal  ${publisher}  Springer New York
    ${year}=  Get Property  form[method="post"] [name="year"]  value
    Should Be Equal  ${year}  2007

    Fill Text  form[method="post"] [name="citation_key"]  imported-handbook
    Click  form[method="post"] button[type="submit"]
    Get Url  ==  ${HOME_URL}/
    Get Text  .flash-success  ==  Book added successfully.
    ${references}=  Get Text  .references
    Should Contain  ${references}  imported-handbook
    Should Contain  ${references}  Physical Properties of Polymers Handbook
    Should Contain  ${references}  Springer New York
    Should Contain  ${references}  2007

DOI import form can be cancelled
    [Tags]  story70
    Go To  ${HOME_URL}
    Click  text=Add by DOI
    Get Element States  dialog#add_doi_dialog  contains  visible
    Fill Text  dialog#add_doi_dialog input[name="doi"]  10.1007/978-0-387-69002-5
    Click  dialog#add_doi_dialog button:has-text("Cancel")
    Get Url  ==  ${HOME_URL}/
    ${dialog_states}=  Get Element States  dialog#add_doi_dialog
    Should Contain  ${dialog_states}  hidden
    Get Text  body  *=  No sources available.

Empty DOI is rejected
    [Tags]  story70
    Go To  ${HOME_URL}
    Click  text=Add by DOI
    Get Element States  dialog#add_doi_dialog  contains  visible
    Click  dialog#add_doi_dialog button:has-text("Add")
    Get Url  ==  ${HOME_URL}/
    Get Text  .flashes  *=  DOI cannot be empty.
    Get Text  body  *=  No sources available.
