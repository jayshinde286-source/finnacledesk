# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check .|
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report .|
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.Module 1: Architecture is chat page(UI) POST main.py(server backend), calls handle.py(handler) , calls call_gemini().
chat page is the user interface to interact(frontend client),sends request to Server,calls handler for message processing and logic,then aa call is made to gemini to get a response(AI integration).All this is needed for seemless user interaction in chat.
Module 3a:MCP server with claims tool and runtime connecting to it have been added in this module.This keeps data acccess seperate from AI.We will not add filter on parameters and no input will be given to the tool
Module 3b:Split handler.py's work into guard.py blockig other employee's ID in code before AI call and agent.py using a LangGraph loop where the AI decides which tool to use .Each tool implements a vital function.MCP isolates data access,guard enforces privacybefore AI call,agents decides appropriate tool with cost limit .
Module 6:1\. Chat Page\
I learned how the chat page takes user questions and receipts and sends them to the backend. It also displays the responses to employees.

2\. Server (main.py)\
I understood how the server receives requests, identifies the employee, and loads their data before processing the request.

3\. Handler (handler.py)\
I learned how the handler manages the overall flow, decides what action to take, and prevents employees from accessing someone else's claims.

4\. Agent (agent.py)\
I understood how an AI agent decides which tools to use, performs tasks, and combines the results to answer questions.

5\. Model and Tools\
I learned how Gemini, handbook search, the claims database, and rule-checking functions work together to complete tasks.

6\. Why Separate Layers?\
I understood why each part has a separate responsibility. This makes the system easier to test, debug, and improve without affecting everything else.

7\. Replay and Testing\
I learned how to test the system using previously recorded AI responses instead of calling Gemini every time. This saves time and API costs while keeping the actual code flow unchanged.

8\. Module 6: Evals\
I learned how to test the complete system against 14 predefined cases, including questions, claims, receipts, and security checks. These tests help ensure the system behaves correctly whenever we make changes.

9\. Overall Learning\
I understood how a complete AI application is built, from the user interface to the AI model. Most importantly, I learned how proper architecture and testing make AI applications more reliable.
2.Module 2:The rule ID quoted from the search allows backward tracability to check accuracy and reliability.The citations and removal of irrelevant IDs , and use of evals further endures that the answer is correct.
Module 6:1\. Rule IDs from Search Results\
I learned how the system searches the company handbook and gets the correct rule IDs. The AI uses these results to answer questions with proper references.

2\. Preventing Made-Up Rules\
I understood how our code checks the rule IDs mentioned by Gemini and removes any IDs that were not found in the search results. This helps reduce incorrect information.

3\. Testing with Evals\
I learned how evals check whether the AI gives correct answers, uses valid rule IDs, and refuses to make up rules that do not exist.

4\. Hallucination Rate\
I understood how the system measures hallucinations by counting answers where the AI invents rule IDs. In our run, it was 0 out of 5 answers (0%).

5\. Receipt Approval Testing\
I learned how evals check whether valid receipts are automatically approved under the correct rules.

6\. Hidden Instructions in Receipts\
I understood how the system handles instructions hidden inside receipt images and prevents the AI from blindly following them. Such cases are sent for manager review instead of automatic approval.

7\. Overall Learning\
I learned how we make AI responses more reliable using search results, code-based checks, and automated testing. This showed me how to control AI mistakes rather than blindly trusting its answers.
3.Module 3a:There is no input given to the tool(no employee ID)  implmented using Pydantic model accepting no fields.
Module 3b:Not allowed to access other employee's data or loop forever (max limit of 4),enforced by guard.py regex block and agent.py's 4call limit in code.
Module 4:The AI cannot approve or refuse claims.It can only read the receipt,extract vendor,date,amaount .The decision is made by decide_claim() ,i.e.,pure code , with no AI call ,file access,no database.Only arguments are passed as input to the python code function.This makes sure that injection through the receipt image cannot influence decision logic.
Module 5:The agent or attacker can't forge or alter approval links,this is ebforced by HMAC signature made with stored secret key in approval.key .Signature is computed(over claim_id.decision.expiry)and compared for matching ,any change rejects the link.It also cant approve or reject claims that need manager_review,the record_decision() requires manager's decision to come through a valid signed linkand sets decided_by ='manager',creating an audit trail.(decided by AI are 'AUTO-001')
4.Module 1:In case of API failure or limiting,it retries the attempt with exponential backoff,then displays a soft ,friendly failure message instead of webpaage failure and waits for Wifi reconnection.As soon as Wifi is back on it reattempts and completes the query.
5.Module 1:the message text and the hardcoded system instruction are sent to the model.the keys in .env should not go to the model.
Module 3a:only CSV claims data goes to the modelwhich is made up.No employee real data.asker ID is always set by desk in request metadat,not from messge.Yes ,the model needs claim data but never control whose data it is.Kys stay in .env,CSV has made up data.
6.Modeule 2:retries use exponential backoff with max limit of 3,vector DB search from handbook uses top k of max  using cosine distance similarity,normal searcha nd filtering in rule ID check.
Module 3b:Use lLangGraph for tracking all the steps as node and edges.No state change happens at edge only direction.State change only happens at node.This improves tracability.The graph based agent  of a loop model to tool step to edge checking loop limit of 4.The Guard enables to match patterns and eliminate invalid section outside agent loop.
Module 4:The duplicate check uses a set of (vendor,date) pairs built once from earlier_claims.this makes duplicate check of complexiti O(1) constant lookup time.A rule card that allows change limitation without changing code entirely
Module 5:Exactly once - means only one conditional update with a signature on link.first click only,after that subsequent clicks are refused.Implement by using a guardeed SQL UPDATE with WHERE status ='manager_review' that returns rowcount to detect if it was first click.The claim's life - it is a state machine with states of 'waiting','approved','rejected',in order.No claim can skip any step or go back.the status field moves through sereis of fixed stepsand transitions are one way.the WHERE clause prevent jumping states.
7.Module 1: one answer costs about 90 tokens and response takes about 2.5 seconds
Module 2:about 300 tokens and about 1 to 2 seconds for answer
Module 3a:about 800 tokens and about 2 to 3 seconds
Module 3b:about 8000 tokens and about 10 to 15 seconds 
Module 4:about 0 tokens and about 0.2 seconds
Module 5:Learned to track AI performance: 16 AI calls, 17K input tokens, 1.6K output tokens, 4 seconds median latency, and approximately $0.01 total cost for 14 eval cases.
8.Module 1 : I built the call_gemini() in gemini_client.py ,with retry logic,token extraction and error handling.I rejected a recommendation about @tracable to be unwrapppable,because it had to wrap the call_gemini() function.I added a tag of Module 1 in github.
Module 2:Built RAG Functions of splitting handbook into 
 rule chunks,convert into embeddings ,store in vector DB ,filter citations to only really existing rules,convert query into embeddings and vectors before using cosine similarity of top  for retreival,use of GUIDE workflow for all approvaal plans.
 Modeule 3a:built claim tool with asker only security.rejected the recommendation about currency symbol and amount type ,kept it to whole numbers with no rupee symbol.followed GUIDE workflow .
 Module 3b : Built guard.py(regex blocks IDs not asker's) and agent.py(LangGraph loop:model decides tools and max limit of 4 calls).Guard rails .No Kiro recommendation rejected. 
 Module 4: I built decide_claim() in this module implementing the 3 financial rules FIN-001 meal limit,FIN-003 deadline,FIN-008 duplicates,in Python code.a receipt is read by gemini and it returns needed information only.then the required info is given as input parameters to the function which takes decision in pure code.I also followed GUIDE workflow.
 Module 5:I built four functions in links.py to create secure approval links, check them, and record manager decisions. I followed the G.U.I.D.E. workflow andrecomendation rejected is that I chose to show a simple "invalid" message for fake or incorrect links, even if they are expired.
 Module 6:I added 2 new receipt evaluation cases using just 14 lines of YAML to test normal approvals and hidden instructions. I followed the G.U.I.D.E. workflow to understand requirements, plan changes, implement, test, and document everything. I also learned how replay and GitHub Actions make automated testing free (₹0) and fast (24 seconds), while maintaining a proper audit trail.
 