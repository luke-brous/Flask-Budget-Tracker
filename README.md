# Flask Budget App

A simple Flask web app to manage budgets.

# Note

There was no use of copilot in the contruction of the code in this repository, I accidently manually asked copilot to review a pull request to see what it would do, all it did was summarize what occured in the merge. We can unfortunately not delete the message or remove copilot as a contributor now. Copilot was NOT used in any other part of the repository.

## Getting Started

1. Clone the repo:
   ```bash
   git clone https://github.com/luke-brous/flask-budget-app.git
   cd flask-budget-app
```

2. MAKE SURE YOU RUN THIS COMMAND BEFORE DOING ANY WORK
```bash
    git pull origin main

```
ensures that we both stay in sync and don't work over top of each other. That command will grab the latest code from github and merges it with your local copy.


3. 

to get changes will staying on rad or luke branch
```bash
    git pull origin main --no-rebase


4. Starting coding session commands
git branch
git checkout rad 

Ending the session (committing and pushing to my branch)

git add . 
git commit -m "message here"
git push -u origin rad

5. Stuff left to add/focus on:
   - budget summary page
   - budgeting progress bars
   - make login/register page work better
   - create a FAQ page, this is a really easy way to get pre defined queries
   - twilio api to alert going over budget
   Stuff from carl for an A proj:
        1. 3 tables on sql
        2. generating data without python
        3. professional css
        4. header and site menu (nav bar)
        5. querying page
        6. listing and grouping querying page
        7. pre defined queries that are ready to be answered if client wants
        8. create index for each column when using where or inner join