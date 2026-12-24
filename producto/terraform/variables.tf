variable "tesis" {
  type        = string
  description = "Raíz de la tesis. Terraform la monta en los contenedores."
}

variable "huggingface" {
  type        = string
  description = "Caché local de Hugging Face con MiniLM."
}
