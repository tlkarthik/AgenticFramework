@echo off
REM ============================================================
REM  LG AI Search – Automated Test Runner
REM  Usage:
REM    run_tests.bat                  -> run all tests
REM    run_tests.bat direct           -> only direct search tests
REM    run_tests.bat guardrails       -> only guardrails tests
REM    run_tests.bat -k "sku"         -> tests matching keyword
REM ============================================================

set LG_API_URL=http://localhost:8000
set LG_API_KEY=lg-demo-key-poc

if "%1"=="direct"       goto direct
if "%1"=="multiattr"    goto multiattr
if "%1"=="crossbrand"   goto crossbrand
if "%1"=="followup"     goto followup
if "%1"=="sku"          goto sku
if "%1"=="comparison"   goto comparison
if "%1"=="typeahead"    goto typeahead
if "%1"=="autocomplete" goto autocomplete
if "%1"=="nba"          goto nba
if "%1"=="facets"       goto facets
if "%1"=="genai"        goto genai
if "%1"=="postback"     goto postback
if "%1"=="guardrails"   goto guardrails
if "%1"=="features"     goto features

REM Default: run all tests with summary report
python -m pytest . -v --tb=short %* 2>&1 | tee test_results.txt
goto end

:direct
python -m pytest test_01_direct_search.py -v --tb=short
goto end

:multiattr
python -m pytest test_02_multi_attribute_search.py -v --tb=short
goto end

:crossbrand
python -m pytest test_03_cross_brand_search.py -v --tb=short
goto end

:followup
python -m pytest test_04_follow_up_queries.py -v --tb=short
goto end

:sku
python -m pytest test_05_sku_search.py -v --tb=short
goto end

:comparison
python -m pytest test_06_product_comparison.py -v --tb=short
goto end

:typeahead
python -m pytest test_07_typeahead.py -v --tb=short
goto end

:autocomplete
python -m pytest test_08_autocomplete.py -v --tb=short
goto end

:nba
python -m pytest test_09_nba.py -v --tb=short
goto end

:facets
python -m pytest test_10_facets.py -v --tb=short
goto end

:genai
python -m pytest test_11_gen_ai_summary.py -v --tb=short
goto end

:postback
python -m pytest test_12_postback.py -v --tb=short
goto end

:guardrails
python -m pytest test_13_guardrails.py -v --tb=short
goto end

:features
python -m pytest test_14_summarised_features.py -v --tb=short
goto end

:end
