package com.chatbot.demo_backend;

import lombok.Getter;
import lombok.Setter;

import java.util.Map;

@Getter
@Setter
public class ChatResponse {
    private String reply;
    private Map<String, String> filters;
}
