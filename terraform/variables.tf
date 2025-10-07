variable "region" {
  type    = string
  default = "us-east-1"
}

variable "function_name" {
  type    = string
  default = "url-shortener-fn"
}

variable "table_name" {
  type    = string
  default = "URLShortener"
}

variable "lambda_runtime" {
  type    = string
  default = "python3.11"
}

variable "lambda_handler" {
  type    = string
  default = "lambda_handler.lambda_handler"
}

variable "code_len" {
  type    = number
  default = 7
}
