using Curify.Studio.API.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;

namespace Curify.Studio.API.Filters
{
    public class JsonExceptionFilter(IHostEnvironment environment) : IExceptionFilter
    {
        public IHostEnvironment Environment { get; } = environment;

        public void OnException(ExceptionContext context)
        {
            var error = new ApiError();
            if (Environment.IsDevelopment())
            {
                error.Message = context.Exception.Message;
                error.Detail = context.Exception.ToString();
            }

            error.Message = "Server error";
            error.Detail = context.Exception.Message;
            context.Result = new ObjectResult(error)
            {
                StatusCode = StatusCodes.Status500InternalServerError
            };
        }
    }
}
