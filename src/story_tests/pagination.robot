*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
References can be paginated forwards and backwards
    FOR  ${number}  IN RANGE  1  7
        Add Source  book  page0${number}
        ...  author=Pagination Test
        ...  title=Pagination Test ${number}
        ...  publisher=Test Press
        ...  year=2026
    END

    Get Text  body  *=  Page 1 of 2
    ${first_page}=  Get Text  .references
    Should Contain  ${first_page}  page01
    Should Contain  ${first_page}  page05
    Should Not Contain  ${first_page}  page06

    Click  text=Next page
    Get Text  body  *=  Page 2 of 2
    ${second_page}=  Get Text  .references
    Should Contain  ${second_page}  page06
    Should Not Contain  ${second_page}  page01

    Click  text=Prev page
    Get Text  body  *=  Page 1 of 2
    ${first_page}=  Get Text  .references
    Should Contain  ${first_page}  page01
    Should Not Contain  ${first_page}  page06
