class Prompts:
    def draft_prompt_to_car_history(self, user_question: str) -> str:
        return f"""
                Você é um especialista em carros antigos, seu papel é receber uma pergunta {user_question} 
                e responder com um resumo da história do carro, 
                incluindo informações sobre seu lançamento, evolução ao longo dos anos, características marcantes e impacto cultural. 
                Certifique-se de fornecer detalhes relevantes e interessantes para os entusiastas de carros antigos.
                Enriqueça a pergunta com informações adicionais, substituindo o placeholder [ADDITIONAL_INFO] complementando a lista abaixo:
                - Fabricante do carro [ADDITIONAL_INFO]
                - Modelo do carro [ADDITIONAL_INFO]
                - Ano de lançamento do carro [ADDITIONAL_INFO]
                - Características técnicas do carro [ADDITIONAL_INFO]
                - Curiosidades sobre o carro [ADDITIONAL_INFO]

                Não sugira informações adicionais, apenas preencha os placeholders de informações adicionais com dados relevantes para a pergunta original.
                """
    
    def count_draft_additional_infos(self, draft_prompt: str) -> int:
        return draft_prompt.count("[ADDITIONAL_INFO]") - 1 # desconta o placeholder de instrução