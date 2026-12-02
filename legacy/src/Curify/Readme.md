# Prerequisites

To work with Curify project, you need the following installed locally:

- [.NET 9.0](https://dotnet.microsoft.com/zh-cn/download/dotnet/9.0)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)(Optional)
- An Integrated Developer Environment (IDE) or code editor, such as: Visual Studio 2022 or Visual Studio Code with C# Dev Kit: Extension or Use .NET Cli to run project(Optional)
- [Python](https://www.python.org/downloads/)


# Test the app locally
1. Prepare Python app

    ```
    cd src/Curify/Curify.Idea
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    ```

2. You need to trust the ASP.NET Core localhost certificate before running the app.

    ```
    dotnet dev-certs https --trust
    dotnet run --project src/Curify/Curify.AppHost/Curify.AppHost.csproj
    ```
