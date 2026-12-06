*** Settings ***
Suite Setup                   Setup
Suite Teardown                Teardown
Test Setup                    Reset Emulation
Test Teardown                 Test Teardown
Resource                      ${RENODEKEYWORDS}

*** Variables ***
${UART}                       sysbus.flexcomm0

*** Test Cases ***
Should Print Hello World On Flexcomm0
    Execute Command           mach create
    Execute Command           machine LoadPlatformDescription ${REPL}
    Execute Command           sysbus LoadELF ${ELF}
    Execute Command           cpu0 VectorTableOffset ${VTOR}
    Execute Command           cpu0 SP ${SP}
    Execute Command           cpu0 PC ${PC}
    Create Terminal Tester    ${UART}
    Start Emulation
    Wait For Line On Uart     Booting Zephyr OS    timeout=20
    Wait For Line On Uart     Hello World!         timeout=10
