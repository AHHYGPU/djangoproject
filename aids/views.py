from django.http import StreamingHttpResponse
from django.views import View
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from openai import OpenAI
import os
import json
# 导入 csrf_exempt
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

@method_decorator(csrf_exempt, name='dispatch')
class TranslateStreamView(View):
    def post(self, request, *args, **kwargs):
        try:
            body = json.loads(request.body.decode('utf-8'))
            text = body.get("text", "")
            target_lang = body.get("target_lang", "zh")
            if not text:
                return StreamingHttpResponse(
                    json.dumps({"error": "缺少 text 参数"}),
                    content_type="application/json",
                    status=400
                )

            client = OpenAI(
                api_key=os.getenv("DEEPSEEK_API_KEY", "sk-fb6d0b7c37054e47b6baa764e5860d6d"),
                base_url="https://api.deepseek.com"
            )

            def stream_chat():
                try:
                    response = client.chat.completions.create(
                        model="deepseek-chat",
                        messages=[
                            {"role": "system", "content": f"你是一个翻译助手，把用户输入翻译成 {target_lang}"},
                            {"role": "user", "content": text},
                        ],
                        stream=True,
                    )

                    for chunk in response:
                        # 有些 SDK 结构不同，防御性判断
                        delta = getattr(chunk.choices[0], "delta", None)
                        if not delta:
                            continue
                        content = getattr(delta, "content", None)
                        if content:
                            # 每次流式发送一个 JSON 格式的数据块
                            sse_dic = {"type": "chunk", "data": content}
                            yield f"data: {json.dumps(sse_dic, ensure_ascii=False)}\n\n"

                        # 最后发送完成标识
                    yield "data: {\"type\": \"done\"}\n\n"

                except Exception as e:
                    # 出错时发送错误信息
                    error_data = {"type": "error", "data": str(e)}
                    yield f"data: {json.dumps(error_data, ensure_ascii=False)}\n\n"

            # 返回流式响应
            response = StreamingHttpResponse(
                stream_chat(),
                content_type="text/event-stream",
            )
            response["Cache-Control"] = "no-cache"
            # response["Connection"] = "keep-alive"
            return response

        except Exception as e:
            return StreamingHttpResponse(
                json.dumps({"error": str(e)}),
                content_type="application/json",
                status=500
            )


class TranslateAPIView(APIView):
    def post(self, request, *args, **kwargs):
        text = request.data.get("text", "")
        target_lang = request.data.get("target_lang", "zh")

        if not text:
            return Response({"error": "缺少 text 参数"}, status=status.HTTP_400_BAD_REQUEST)

        client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY", "sk-fb6d0b7c37054e47b6baa764e5860d6d"),
            base_url="https://api.deepseek.com"
        )

        try:
            # 调用 deepseek 接口让模型做翻译
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": f"你是一个翻译助手，把用户输入翻译成 {target_lang}"},
                    {"role": "user", "content": text},
                ],
                stream=False
            )

            translation = response.choices[0].message.content
            print(translation)

            return Response(
                {"translation": translation},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetAiAPIView(APIView):
    def get(self, request, *args, **kwargs):
        # 从请求里获取参数，例如 ?q=xxx
        prompt = request.query_params.get("q", "Hello")

        # 初始化 deepseek client
        client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY", "sk-fb6d0b7c37054e47b6baa764e5860d6d"),
            base_url="https://api.deepseek.com"
        )

        try:
            # 这里用 stream=False，直接获取完整回答
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "请你简要回答我十个字"},
                    {"role": "user", "content": prompt},
                ],
                stream=False
            )
            print(response)
            # 取出模型的回复内容
            answer = response.choices[0].message.content
            print(answer)

            return Response({"prompt": prompt, "answer": answer}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
