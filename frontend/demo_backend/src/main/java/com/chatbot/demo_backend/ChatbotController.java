package com.chatbot.demo_backend;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class ChatbotController {

    @PostMapping("/chatbot")
    public ChatResponse chatbot(@RequestBody ChatRequest req){
        String message = req.getMessage();
        Map<String, String> filters = new HashMap<>();
        String reply = "";

        //운동 필터
        if (message.contains("수영")){
            filters.put("exercise", "수영");
            reply = "수영 가능한 시설을 찾아드릴게요!";
        } else if (message.contains("헬스") || message.contains("운동")){
            filters.put("exercise", "헬스");
            reply = "헬스 관련 시설을 추천해드릴게요.";
        } else {
            reply = "말씀하신 내용을 기반으로 추천해볼게요!";
        }

        //위치 필터
        if (message.contains("유성구")) {
            filters.put("location", "유성구");
        } else if (message.contains("동구")) {
            filters.put("location", "동구");
        }

        //응답 생성
        ChatResponse response = new ChatResponse();
        response.setReply(reply);
        response.setFilters(filters);

        return response;
    }
}
