using Azure.Storage.Blobs;
using Azure.Storage.Queues;
using Curify.Studio.API.Entities;
using Curify.Studio.API.Filters;
using Curify.Studio.API.Helpers;
using Curify.Studio.API.Infrastructure.Repository;
using Microsoft.AspNetCore.Http.Features;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Azure;
using Newtonsoft.Json.Serialization;
using Polly.Extensions.Http;
using Polly;
using Stripe; // Needed for StripeConfiguration
using Microsoft.AspNetCore.Authentication.JwtBearer; // Needed for JWT
using Microsoft.IdentityModel.Tokens; // Needed for TokenValidationParameters and SymmetricSecurityKey
using System.Text; // Needed for Encoding.ASCII.GetBytes
using Curify.Studio.API.Services; // Needed for ITokenService and JwtTokenService
using static Curify.Studio.API.Services.JwtTokenService; // Needed for JwtSettings (if it's an inner class)
using Microsoft.AspNetCore.Identity; // Needed for IPasswordHasher

var builder = WebApplication.CreateBuilder(args);

// --- JWT Configuration (Move this to Services or a dedicated config class ideally) ---
// If JwtSettings is an inner class of JwtTokenService, keep this here or define it outside.
// As defined in the previous response, JwtSettings is inside JwtTokenService.
// Let's define a simple public class outside or retrieve settings directly.
// For simplicity here, we'll retrieve directly or assume JwtSettings is accessible.
var jwtSettings = builder.Configuration.GetSection("Jwt").Get<JwtSettings>(); // Assuming JwtSettings is accessible here

// Validate JWT settings are loaded
if (jwtSettings == null || string.IsNullOrEmpty(jwtSettings.Secret) || string.IsNullOrEmpty(jwtSettings.Issuer) || string.IsNullOrEmpty(jwtSettings.Audience))
{
    // Handle missing or incomplete JWT configuration (e.g., log error and exit)
    throw new InvalidOperationException("JWT configuration is missing or incomplete in appsettings.json.");
}

var key = Encoding.ASCII.GetBytes(jwtSettings.Secret);
// --- End JWT Configuration ---


// Add services to the container.
builder.Services.AddDbContext<ApplicationDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("AZURE_SQL_CONNECTIONSTRING")));

builder.Services.Configure<FormOptions>(options =>
{
    options.MultipartBodyLengthLimit = 524288000; // 500 MB limit
});

builder.Services.AddAzureClients(clientBuilder =>
{
   string storageConnection = builder.Configuration["AzureStorage:StorageConnection"]!;
   clientBuilder.AddBlobServiceClient(storageConnection);
   clientBuilder.AddQueueServiceClient(storageConnection);
});

builder.Services.AddSingleton(provider =>
{
   var connectionString = builder.Configuration["AzureStorage:StorageConnection"]!;
   return new Dictionary<string, QueueClient>
   {
       { "TranslateQueue", new QueueClient(connectionString, builder.Configuration["AzureStorage:TranslateQueueName"]) },
       { "UpdateTranslateQueue", new QueueClient(connectionString, builder.Configuration["AzureStorage:UpdateTranslateQueueName"]) },
   };
});

// Keep this registration for the Dictionary of QueueClients:
builder.Services.AddSingleton(provider =>
{
   var connectionString = builder.Configuration["AzureStorage:StorageConnection"]!;
   return new Dictionary<string, QueueClient>
   {
       { "TranslateQueue", new QueueClient(connectionString, builder.Configuration["AzureStorage:TranslateQueueName"]) },
       { "UpdateTranslateQueue", new QueueClient(connectionString, builder.Configuration["AzureStorage:UpdateTranslateQueueName"]) },
   };
});

// builder.Services.AddHttpClient<FastClient>(client =>
// {
//     client.Timeout = TimeSpan.FromSeconds(30);
//     // Configure Base Address if FastClient calls an HTTP trigger Azure Function
//     // client.BaseAddress = new Uri(builder.Configuration["FastClient:BaseUrl"]!);
// }).AddPolicyHandler(GetRetryPolicy());

builder.Services.AddSingleton(provider =>
{
    var connectionString = builder.Configuration["AzureStorage:StorageConnection"]!;
    return new BlobContainerClient(connectionString, builder.Configuration["AzureStorage:ContainerName"]);
});

builder.Services.AddControllers(config =>
{
    config.Filters.Add<JsonExceptionFilter>();
}).AddNewtonsoftJson(setup =>
{
    setup.SerializerSettings.ContractResolver =
        new CamelCasePropertyNamesContractResolver();
    setup.SerializerSettings.DateTimeZoneHandling = Newtonsoft.Json.DateTimeZoneHandling.Local;
});

// Learn more about configuring Swagger/OpenAPI at https://aka.ms/aspnetcore/swashbuckle
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

// Add AutoMapper
builder.Services.AddAutoMapper(AppDomain.CurrentDomain.GetAssemblies());

// Register Repositories
builder.Services.AddScoped<IRepositoryWrapper, RepositoryWrapper>();
// If using the generic repository pattern correctly, specific repositories might not need explicit registration here
// if they are created within the RepositoryWrapper.

// --- Configure JWT Authentication Middleware ---
builder.Services.AddAuthentication(options =>
{
    options.DefaultAuthenticateScheme = JwtBearerDefaults.AuthenticationScheme;
    options.DefaultChallengeScheme = JwtBearerDefaults.AuthenticationScheme;
})
.AddJwtBearer(options =>
{
    options.TokenValidationParameters = new TokenValidationParameters
    {
        ValidateIssuer = true, // Validate the server that created the token
        ValidateAudience = true, // Validate the recipient of the token is authorized to receive it
        ValidateLifetime = true, // Validate the token's expiration
        ValidateIssuerSigningKey = true, // Validate the signing key

        ValidIssuer = jwtSettings.Issuer,
        ValidAudience = jwtSettings.Audience,
        IssuerSigningKey = new SymmetricSecurityKey(key)
    };
});

// Add Authorization
builder.Services.AddAuthorization(); // Add this after AddAuthentication

// --- Register the Token Service ---
builder.Services.AddScoped<ITokenService, JwtTokenService>(); // Register your token service

// --- Register other services needed by controllers/services ---
// Register the Password Hasher
builder.Services.AddScoped<IPasswordHasher<User>, PasswordHasher<User>>();
// Register other services like CreditService, PaymentService, etc. as needed
// builder.Services.AddScoped<ICreditService, CreditService>();

var app = builder.Build();

// Configure the HTTP request pipeline.
//if (app.Environment.IsDevelopment())
//{
    app.UseSwagger();
    app.UseSwaggerUI();
//}

app.UseHttpsRedirection();

app.UseCors(); // Configure CORS policies if needed

// --- Add Authentication and Authorization Middleware ---
app.UseAuthentication(); // Must be before UseAuthorization
app.UseAuthorization(); // Must be after UseRouting and UseAuthentication

app.UseStaticFiles(); // Keep if serving static files

app.MapControllers();

app.Run();

// --- Helper method for HttpClient retry policy ---
static IAsyncPolicy<HttpResponseMessage> GetRetryPolicy()
{
    return HttpPolicyExtensions
        .HandleTransientHttpError() // Handle transient network errors
        .WaitAndRetryAsync(3, retryAttempt => TimeSpan.FromSeconds(Math.Pow(2, retryAttempt))); // Retry up to 3 times with exponential backoff
}

// --- Define JwtSettings class if it's not in a separate file ---
// If JwtSettings is an inner class of JwtTokenService, it might need to be a separate public class.
// Or you can access config values directly in JwtTokenService without a dedicated class.
// For this Program.cs to compile, we need a JwtSettings class accessible here.
public class JwtSettings // Define this class, perhaps in Services/JwtTokenService.cs or a dedicated Config/ folder
{
    public string Secret { get; set; } = string.Empty;
    public string Issuer { get; set; } = string.Empty;
    public string Audience { get; set; } = string.Empty;
    public int ExpirationMinutes { get; set; }
}