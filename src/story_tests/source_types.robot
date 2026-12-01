*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
Add source opens the source type selector
    [Tags]  story18
    Go To  ${HOME_URL}
    Click  text=Add source
    Get Url  ==  ${HOME_URL}/new_source
    Get Text  h2  ==  Select source type
    ${selector_states}=  Get Element States  id=source_type
    Should Contain  ${selector_states}  visible
    Get Element Count  id=source_type >> option  >=  4

Each source type opens its matching form
    [Tags]  story18
    Go To  ${HOME_URL}/new_source
    Select Options By  id=source_type  label  Book
    Click  text=Continue
    Get Title  ==  Add book
    Get Text  h2  ==  Add book
    ${action}=  Get Attribute  form[method="post"]  action
    Should Be Equal  ${action}  /create_source/book

    Go To  ${HOME_URL}/new_source
    Select Options By  id=source_type  label  Article
    Click  text=Continue
    Get Title  ==  Add article
    Get Text  h2  ==  Add article
    ${action}=  Get Attribute  form[method="post"]  action
    Should Be Equal  ${action}  /create_source/article

    Go To  ${HOME_URL}/new_source
    Select Options By  id=source_type  label  Conference paper
    Click  text=Continue
    Get Title  ==  Add conference paper
    Get Text  h2  ==  Add conference paper
    ${action}=  Get Attribute  form[method="post"]  action
    Should Be Equal  ${action}  /create_source/inproceedings

Each source form can return to source type selection
    [Tags]  story18
    Go To  ${HOME_URL}/new_source?type=book
    Click  text=Back to source types
    Get Url  ==  ${HOME_URL}/new_source
    Get Text  h2  ==  Select source type

    Go To  ${HOME_URL}/new_source?type=article
    Click  text=Back to source types
    Get Url  ==  ${HOME_URL}/new_source
    Get Text  h2  ==  Select source type

    Go To  ${HOME_URL}/new_source?type=inproceedings
    Click  text=Back to source types
    Get Url  ==  ${HOME_URL}/new_source
    Get Text  h2  ==  Select source type

Selecting source types does not add a source
    [Tags]  story18
    Go To  ${HOME_URL}
    Click  text=Add source
    Select Options By  id=source_type  label  Book
    Click  text=Continue
    Select Options By  id=source_type  label  Article
    Click  text=Continue
    Select Options By  id=source_type  label  Conference paper
    Click  text=Continue
    Go To  ${HOME_URL}
    Get Text  body  *=  No sources available.

New source types can be selected and open their forms
    [Tags]  story62
    [Template]  Source type opens its form
    mastersthesis
    techreport
    misc

New source types can be added and are shown in the source listing
    [Tags]  story62
    [Template]  Added source is shown in the listing
    mastersthesis  author=Linus Torvalds  
    ...            title=Linux: A Portable Operating System
    ...            school=University of Helsinki  
    ...            year=1997
    techreport     author=Lawrence Page and Sergey Brin and Rajeev Motwani and Terry Winograd
    ...            title=The PageRank Citation Ranking: Bringing Order to the Web
    ...            institution=Stanford InfoLab  
    ...            year=1999

Misc source can be added with only a title
    [Tags]  story62
    Added source is shown in the listing  misc  title=The Python Language Reference

*** Keywords ***
Source type opens its form
    [Arguments]  ${source_type}
    Go To  ${HOME_URL}/new_source
    Select Options By  id=source_type  value  ${source_type}
    Click  text=Continue
    ${action}=  Get Attribute  form[method="post"]  action
    Should Be Equal  ${action}  /create_source/${source_type}

Added source is shown in the listing
    [Arguments]  ${source_type}  &{fields}
    Reset Database
    Go To  ${HOME_URL}/new_source?type=${source_type}
    Fill Text  form[method="post"] [name="citation_key"]  story62-${source_type}
    FOR  ${name}  ${value}  IN  &{fields}
        Fill Text  form[method="post"] [name="${name}"]  ${value}
    END
    Click  form[method="post"] >> [type="submit"]
    Get Url  ==  ${HOME_URL}/
    ${references}=  Get Text  .references
    Should Contain  ${references}  ${source_type}
    FOR  ${name}  ${value}  IN  &{fields}
        Should Contain  ${references}  ${value}
    END
