output "invoke_url" {
  value = aws_apigatewayv2_api.api.api_endpoint
}

output "lambda_name" {
  value = aws_lambda_function.fn.function_name
}

output "table_name" {
  value = aws_dynamodb_table.urls.name
}
