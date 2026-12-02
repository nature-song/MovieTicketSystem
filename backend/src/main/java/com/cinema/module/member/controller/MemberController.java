package com.cinema.module.member.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.member.service.MemberService;
import com.cinema.module.member.vo.MemberLevelVO;
import com.cinema.module.member.vo.MemberProgressVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 会员等级接口。
 */
@Tag(name = "会员", description = "等级体系与成长进度")
@RestController
@RequestMapping("/api/v1/members")
@RequiredArgsConstructor
public class MemberController {

    private final MemberService memberService;

    @Operation(summary = "会员等级列表")
    @GetMapping("/levels")
    public R<List<MemberLevelVO>> levels() {
        return R.ok(memberService.listLevels());
    }

    @Operation(summary = "当前用户的会员成长进度（需登录）")
    @GetMapping("/me/progress")
    public R<MemberProgressVO> progress() {
        return R.ok(memberService.progress(UserContext.getUserId()));
    }
}
