import json
import logging
from django.http import StreamingHttpResponse
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .client import build_deepseek_client
from .throttles import AiRequestRateThrottle


logger = logging.getLogger(__name__)


class TranslateStreamView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [AiRequestRateThrottle]

    def post(self, request, *args, **kwargs):
        text = request.data.get("text", "").strip()
        target_lang = request.data.get("target_lang", "zh")
        if not text:
            return Response({"error": "缺少 text 参数"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            client = build_deepseek_client()
        except RuntimeError as exc:
            logger.exception("DeepSeek client is not configured")
            return Response({"error": str(exc)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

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
                    delta = getattr(chunk.choices[0], "delta", None)
                    if not delta:
                        continue
                    content = getattr(delta, "content", None)
                    if content:
                        payload = {"type": "chunk", "data": content}
                        yield f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

                yield "data: {\"type\": \"done\"}\n\n"
            except Exception:
                logger.exception("Translate stream request failed")
                error_data = {"type": "error", "data": "翻译服务暂时不可用，请稍后再试"}
                yield f"data: {json.dumps(error_data, ensure_ascii=False)}\n\n"

        response = StreamingHttpResponse(
            stream_chat(),
            content_type="text/event-stream",
        )
        response["Cache-Control"] = "no-cache"
        return response


class TranslateAPIView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [AiRequestRateThrottle]

    def post(self, request, *args, **kwargs):
        text = request.data.get("text", "").strip()
        target_lang = request.data.get("target_lang", "zh")

        if not text:
            return Response({"error": "缺少 text 参数"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            client = build_deepseek_client()
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": f"你是一个翻译助手，把用户输入翻译成 {target_lang}"},
                    {"role": "user", "content": text},
                ],
                stream=False
            )

            translation = response.choices[0].message.content
            return Response({"translation": translation}, status=status.HTTP_200_OK)
        except RuntimeError as exc:
            logger.exception("DeepSeek client is not configured")
            return Response({"error": str(exc)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except Exception:
            logger.exception("Translate request failed")
            return Response({"error": "翻译服务暂时不可用，请稍后再试"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetAiAPIView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [AiRequestRateThrottle]

    def get(self, request, *args, **kwargs):
        prompt = request.query_params.get("q", "Hello").strip()

        try:
            client = build_deepseek_client()
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "请你简要回答我十个字"},
                    {"role": "user", "content": prompt},
                ],
                stream=False
            )
            answer = response.choices[0].message.content
            return Response({"prompt": prompt, "answer": answer}, status=status.HTTP_200_OK)
        except RuntimeError as exc:
            logger.exception("DeepSeek client is not configured")
            return Response({"error": str(exc)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except Exception:
            logger.exception("AI request failed")
            return Response({"error": "AI 服务暂时不可用，请稍后再试"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
