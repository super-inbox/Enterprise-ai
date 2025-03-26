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

var builder = WebApplication.CreateBuilder(args);

// Add services to the container.
builder.Services.AddDbContext<ApplicationDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("AZURE_SQL_CONNECTIONSTRING")));

builder.Services.Configure<FormOptions>(options =>
{
    options.MultipartBodyLengthLimit = 524288000; // 500 MB limit
});

//builder.Services.AddAzureClients(clientBuilder =>
//{
//    string storageConnection = builder.Configuration["AzureStorage:StorageConnection"]!;
//    clientBuilder.AddBlobServiceClient(storageConnection);
//    clientBuilder.AddQueueServiceClient(storageConnection);
//});

//builder.Services.AddSingleton(provider =>
//{
//    var connectionString = builder.Configuration["AzureStorage:StorageConnection"]!;
//    return new Dictionary<string, QueueClient>
//    {
//        { "TranslateQueue", new QueueClient(connectionString, builder.Configuration["AzureStorage:TranslateQueueName"]) },
//        { "UpdateTranslateQueue", new QueueClient(connectionString, builder.Configuration["AzureStorage:UpdateTranslateQueueName"]) },
//    };
//});

builder.Services.AddHttpClient<FastClient>(client =>
{
    client.Timeout = TimeSpan.FromSeconds(30);
}).AddPolicyHandler(GetRetryPolicy());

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
builder.Services.AddAutoMapper(AppDomain.CurrentDomain.GetAssemblies());
builder.Services.AddScoped<IRepositoryWrapper, RepositoryWrapper>();

var app = builder.Build();

// Configure the HTTP request pipeline.
//if (app.Environment.IsDevelopment())
//{
app.UseSwagger();
app.UseSwaggerUI();
//}

app.UseHttpsRedirection();

app.UseCors();

app.UseAuthorization();

app.UseStaticFiles();

app.MapControllers();

app.Run();

static IAsyncPolicy<HttpResponseMessage> GetRetryPolicy()
{
    return HttpPolicyExtensions
        .HandleTransientHttpError()
        .WaitAndRetryAsync(3, retryAttempt => TimeSpan.FromSeconds(Math.Pow(2, retryAttempt)));
}