from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from prompts_templates import Prompts

load_dotenv()

llm = init_chat_model("gpt-5-mini", temperature=0)

prompts = Prompts()

user_question = "Fale sobre o HB20 no Brasil."

draft_template = PromptTemplate.from_template(prompts.draft_prompt_to_car_history("{user_question}"))


def it_ret_gen_cars(user_question: str) -> str:
    draft_prompt = draft_template.format(user_question=user_question)
    additional_infos_count = prompts.count_draft_additional_infos(draft_prompt)

    chain = llm | StrOutputParser()

    draft_itens = draft_prompt.split("[ADDITIONAL_INFO]")

    #print(f"DRAFT PROMPT BEFORE FILLING ADDITIONAL INFO:\n{draft_prompt}\n")

    for i in range(additional_infos_count):
        item_label = draft_itens[i+1].split('\n')[-1].strip()
        # print(f">>Draft item {i+1}: {item_label}")
        fill_prompt = f"Responda de forma objetiva e curta sobre o carro da pergunta '{user_question}': {item_label}"
        additional_info = chain.invoke(fill_prompt)
        draft_prompt = draft_prompt.replace("[ADDITIONAL_INFO]", additional_info, 1)
        # print(f"Fill the Additional info {i+1}: {additional_info}")

    print(f"DRAFT PROMPT AFTER FILLING ADDITIONAL INFO:\n{draft_prompt}\n")
    # exibe a resposta final após preencher todos os placeholders de informações adicionais
    response = chain.invoke(draft_prompt)
    return response

if __name__ == "__main__":
    final_response = it_ret_gen_cars(user_question)
    fwrite = open("final_response.md", "w")
    fwrite.write(f"# {user_question}\n\n")
    fwrite.write(final_response)
    fwrite.close()