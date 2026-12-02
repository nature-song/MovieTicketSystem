package com.cinema.common.exception;

import com.cinema.common.constant.ErrorCode;
import lombok.Getter;

/**
 * 业务异常。由 Service 层抛出，交给全局异常处理器统一转换。
 */
@Getter
public class BizException extends RuntimeException {

    private final int code;

    public BizException(int code, String message) {
        super(message);
        this.code = code;
    }

    public BizException(String message) {
        this(ErrorCode.SYSTEM_ERROR, message);
    }
}
