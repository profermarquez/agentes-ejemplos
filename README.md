ollama list
NAME                          ID              SIZE      MODIFIED
Eomer/gpt-3.5-turbo:latest    265d94025b3a    3.8 GB    6 days ago
deepseek-coder-v2:latest      63fb193b3a9b    8.9 GB    2 weeks ago

https://docs.phidata.com/introduction
http://github.com/microsoft/agent-framework
https://crewai.com/


virtualenv env
env/Scripts/activate
pip install -U phidata ollama
python agentes_ollama_phidata.py

virtualenv env2
.\env2\Scripts\activate
pip install -U autogen-agentchat "autogen-ext[ollama]"
pip install pandas
python autogen_ollama_dos_modelos1.py
python autogen_ollama_dos_modelos2.py
python autogen_ollama_dos_modelos3.py

virtualenv env3
.\env3\Scripts\activate
pip install -U crewai pandas
python crewai_ollama_dos_modelos3.py

virtualenv env4
.\env4\Scripts\activate
cd .\symphony-ejemplo-csv\
pip install -r requirements.txt
git clone https://github.com/openai/symphony
cd symphony/elixir
winget install jdx.mise (reiniciar editor)
mise trust
mise install
mise exec -- mix setup
mise exec -- mix build
mise exec -- escript .\bin\symphony ..\..\WORKFLOW.md --i-understand-that-this-will-be-running-without-the-usual-guardrails
