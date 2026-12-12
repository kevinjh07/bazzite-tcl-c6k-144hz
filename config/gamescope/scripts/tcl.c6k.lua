-- ~/.config/gamescope/scripts/tcl.c6k.lua
gamescope.config.known_displays.tcl_c6k = {
    pretty_name = "TCL C6K",
    dynamic_refresh_rates = { 60, 120, 144 },
    dynamic_modegen = function(base_mode, refresh)
        local mode = base_mode
        gamescope.modegen.set_resolution(mode, 3840, 2160)
        if refresh >= 144 then
            -- mesmos totais do modo CVT reduzido que o KDE gerou
            gamescope.modegen.set_h_timings(mode, 48, 32, 80)    -- htotal 4000
            gamescope.modegen.set_v_timings(mode, 3, 5, 146)     -- vtotal 2314
        else
            -- timings CTA que a própria TV declara para 60 e 120 Hz
            gamescope.modegen.set_h_timings(mode, 176, 88, 296)  -- htotal 4400
            gamescope.modegen.set_v_timings(mode, 8, 10, 72)     -- vtotal 2250
        end
        mode.clock = gamescope.modegen.calc_max_clock(mode, refresh)
        mode.vrefresh = gamescope.modegen.calc_vrefresh(mode)
        return mode
    end,
    matches = function(display)
        if display.vendor == "TOL" and display.model == "Beyond TV" then
            return 5000
        end
        return -1
    end,
}
