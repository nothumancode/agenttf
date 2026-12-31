(() => {
  const stage = document.querySelector("#blood");
  const flow = stage.querySelector(".flow");
  const title = stage.querySelector("h2");
  const outline = stage.querySelector(".lettering path");
  const masters = {"Blood":{"B":[[45,0,45,0,45,0,45,0,45,0,45,373,45,746,179,746,313,746,380.5,746,428.312,735.875,444.25,732.5,458,728,485.5,719,505.5,704.625,525.5,690.25,538,670.5,544.25,660.625,548.938,649.156,563,614.75,563,566,563,518,553.5,486,544,454,519.5,435,495,416,450.5,404.5,406,393,336,386,415,376,465.5,361,516,346,543,323.5,570,301,580.5,270,591,239,591,197,591,150,578,113.5,565,77,534,51.5,503,26,449,13,395,0,313,0],[241,155,246.5,155,252,155,299,155,327.5,158.5,337,159.667,344.944,161.444,360.833,165,370.5,171,380.167,177,385.611,185.222,388.333,189.333,390,194,395,208,395,230,395,256,379.222,272.444,371.333,280.667,359.5,286.5,347.667,292.333,330.556,296.222,296.333,304,241,304],[241,458,287,458,316,462.5,330.5,464.75,341.25,469.375,352,474,359,481,373,495,373,524,373,538,370,550,367,562,356,571,345,580,322,585.5,299,591,258,591,249.5,591,241,591]],"L":[[45,0,45,0,45,0,45,0,45,0,45,334.5,45,669,45,669,45,669,45,669,45,669,143,707.5,241,746,241,746,241,746,241,746,241,746,241,450.5,241,155,323.5,155,406,155,406,155,406,155,406,155,406,155,406,155,406,155,406,155,406,155,406,155,406,155,444.5,77.5,483,0]],"O":[[328,755,393.6,755,442.24,742.84,454.4,739.8,465.5,736,498.8,724.6,524,704.2,540.8,690.6,554,673,567.2,655.4,577.44,633.08,592.8,599.6,601.5,555.5,604.4,540.8,606.72,524.68,616,460.2,616,373.0,616,290.6,605.76,227.4,603.2,211.6,600,197,590.4,153.2,574.14,119.3,563.3,96.7,549.5,78.5,535.7,60.3,518.62,46.02,493,24.6,460,12,449,7.8,437.12,4.44,389.6,-9.0,328,-9,265.6,-9,217.92,4.44,206,7.8,195,12.0,162,24.6,136.38,46.02,119.3,60.3,105.5,78.5,91.7,96.7,80.86,119.3,64.6,153.2,55,197,51.8,211.6,49.24,227.4,39,290.6,39,373,39,460.2,48.28,524.68,50.6,540.8,53.5,555.5,62.2,599.6,77.56,633.08,87.8,655.4,101,673,114.2,690.6,131,704.2,156.2,724.6,189.5,736,200.6,739.8,212.8,742.84,261.6,755,328,755],[331,600,329,600,322,583.5,320.6,580.2,319.06,576.44,312.9,561.4,304.5,539,300.3,527.8,296.1,515.72,289.8,497.6,283.5,477.5,277.2,457.4,271.26,436.76,267.3,423,263.5,409,255.9,381,250.54,355.88,249.2,349.6,248,343.5,242,313,242,292,242,259,248.469,232.188,250.625,223.25,253.5,215,259.25,198.5,267,185.75,274.75,173,284.5,164,289.375,159.5,294.531,156.125,310,146,328,146,345.25,146,360.531,156.125,365.625,159.5,370.5,164,380.25,173,388,185.75,395.75,198.5,401.5,215,404.375,223.25,406.531,232.188,413,259,413,292,413,313,407.5,343.5,406.4,349.6,405.18,355.88,400.3,381,393.5,409,390.1,423,386.46,436.76,381,457.4,375,477.5,369,497.6,363.18,515.72,359.3,527.8,355.5,539,347.9,561.4,342.22,576.44,340.8,580.2,339.5,583.5,333,600,331,600]],"D":[[45,0,45,0,45,0,45,0,45,0,45,373,45,746,192.5,746,340,746,408,746,455,732.5,502,719,531.5,694,561,669,578,635,595,601,602,559.5,609,518,610.5,470.5,612,423,612,373,612,301,605,242.5,600.333,203.5,591.222,170.278,586.667,153.667,581,138.5,564,93,533.5,62.5,523.333,52.333,511.278,43.778,487.167,26.667,455.5,16.0,408,0,340,0],[241,155,274.6,155,301.72,162.56,308.5,164.45,314.875,166.812,325.5,170.75,335,176,342.6,180.2,349.46,185.46,359.75,193.35,368.375,203.625,377,213.9,383.96,226.56,388.6,235,392.5,244.5,397.375,256.375,401.031,270.344,403.225,278.725,404.98,287.86,412,324.4,412,373,412,407.4,407.52,439.56,406.4,447.6,405,455.5,400.8,479.2,393.36,499.66,388.4,513.3,382,525.5,375.6,537.7,367.52,547.82,355.4,563,339.5,573.5,334.2,577,328.4,579.8,305.2,591,274,591,257.5,591,241,591]]},"Blood Mono":{"B":[[68,0,68,0,68,0,68,0,68,0,68,352,68,704,181.5,704,295,704,348.25,704,388.188,693.375,401.5,689.833,413.333,685.111,437.0,675.667,454.75,661.5,472.5,647.333,484.333,628.444,490.25,619,494.688,608.375,508,576.5,508,534,508,492,501.5,462.5,495,433,478,413.5,461,394,430.5,382.5,400,371,352,365,408,355,443.5,340.5,479,326,498,305,517,284,524.5,255,532,226,532,186,532,142,521,107.5,510,73,483.5,49,457,25,411,12.5,365,0,295,0],[198,115,214,115,230,115,275.75,115,308.562,119.781,319.5,121.375,329,123.5,348,127.75,361.875,135.125,375.75,142.5,384.5,153,388.875,158.25,392.156,164.375,402,182.75,402,209,402,243,381.5,263.5,371.25,273.75,354.875,281.375,338.5,289,316,294,271,304,198,304],[198,418,261.333,418,302.222,426.889,322.667,431.333,337.5,438,352.333,444.667,362.222,454.111,382,473,382,503,382,521,377,536.5,372,552,358,563.5,344,575,317.5,582,291,589,248,589,223,589,198,589]],"L":[[102,0,102,0,102,0,102,0,102,0,102,352,102,704,102,704,102,704,102,704,102,704,167,704,232,704,232,704,232,704,232,704,232,704,232,409.5,232,115,342.5,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,475.5,57.5,498,0]],"O":[[300,716,351.2,716,390.56,703.2,400.4,700,409.5,696,436.8,684,457.98,663.54,472.1,649.9,483.5,632.5,494.9,615.1,503.9,593.54,517.4,561.2,525.5,519.5,528.2,505.6,530.36,490.56,539,430.4,539,352,539,281.2,529.16,223.76,526.7,209.4,523.625,195.875,514.4,155.3,499.64,122.24,489.8,100.2,477.5,81.5,465.2,62.8,450.72,47.84,429,25.4,402.375,11.375,393.5,6.7,384.08,2.96,346.4,-12.0,300,-12.0,253.6,-12.0,216,2.96,206.6,6.7,197.75,11.375,171.2,25.4,149.6,47.84,135.2,62.8,123,81.5,110.8,100.2,101.04,122.24,86.4,155.3,77.25,195.875,74.2,209.4,71.76,223.76,62.0,281.2,62.0,352,62,430.4,70.32,490.56,72.4,505.6,75,519.5,82.8,561.2,96.18,593.54,105.1,615.1,116.5,632.5,127.9,649.9,142.02,663.54,163.2,684,190.5,696,199.6,700,209.44,703.2,248.8,716,300,716],[290,601,277.5,601,265.694,590.583,263.333,588.5,261,586,251.667,576,243.444,560.889,239.333,553.333,235.5,544.5,229.75,531.25,224.625,516.125,219.5,501,215,484,212,472.667,209.444,460.833,204.333,437.167,201,411.5,200.167,405.083,199.472,398.653,196,366.5,196,334,196,281.5,203.875,239.125,206.5,225,210,212,217,186,226.375,165.875,235.75,145.75,247.5,131.5,253.375,124.375,259.594,119.031,278.25,103,300,103,321.75,103,340.406,119.031,346.625,124.375,352.5,131.5,364.25,145.75,373.625,165.875,383,186,390,212,393.5,225,396.125,239.125,404,281.5,404,334,404,366.5,399.139,398.653,398.167,405.083,397,411.5,392.333,437.167,385.444,460.833,382,472.667,378,484,372,501,365.25,516.125,358.5,531.25,351,544.5,346,553.333,340.889,560.889,330.667,576,320,586,317.333,588.5,314.722,590.583,301.667,601,290,601]],"D":[[68,0,68,0,68,0,68,0,68,0,68,352,68,704,147,704,226,704,278.333,704,321.556,694.556,364.778,685.111,398.889,666.222,433,647.333,458,619,483,590.667,499.667,551.556,516.333,512.444,524.667,462.556,533,412.667,533,352,533,279.4,519.86,222.28,511.1,184.2,496.5,153,489.2,137.4,480.62,123.42,454.88,81.48,417.62,54.12,405.2,45.0,391.5,37.5,364.1,22.5,332.14,13.5,284.2,0,226.0,0],[198,115,246.8,115,281.84,123,290.6,125,298.5,127.5,311.667,131.667,322.889,137.5,331.867,142.167,339.6,147.9,351.2,156.5,360,167.5,368.8,178.5,375.52,192.38,380,201.633,383.556,212.167,388,225.333,391,240.5,392.8,249.6,394.24,259.52,400,299.2,400,352,400,389.6,396.16,424.32,395.2,433,394,441.5,390.4,467,382.84,489.26,377.8,504.1,371,517.5,364.2,530.9,354.92,541.98,341,558.6,321.5,570,315,573.8,307.68,576.84,278.4,589,236,589,217,589,198,589]]},"Blood Sans":{"B":[[70,0,70,0,70,0,70,0,70,0,70,358,70,716,209,716,348,716,405,716,453,703.5,469,699.333,483.556,693.944,512.667,683.167,536,667.5,559.333,651.833,575.556,632.611,583.667,623,590,612.5,609,581,609,543,609,506,600,476.5,591,447,568,426,545,405,503.5,391.5,462,378,397,371,472,361,519.5,346.5,567,332,593,310.5,619,289,628.5,259,638,229,638,189,638,144,624.5,109,611,74,579,49.5,547,25,490.5,12.5,434,0,348,0],[207,121,230.5,121,254,121,319.25,121,366.219,125.781,381.875,127.375,395.5,129.5,422.75,133.75,442.75,141,462.75,148.25,475.5,158.5,481.875,163.625,486.656,169.656,501,187.75,501,214,501,247,471.5,267.5,456.75,277.75,433.25,285.25,409.75,292.75,377.5,297.5,313,307,207,307],[207,427,300,427,359.5,438,389.25,443.5,411.25,451,433.25,458.5,447.5,468,476,487,476,511,476,528,468.5,543,461,558,440.5,570,420,582,381,588.5,342,595,280,595,243.5,595,207,595]],"L":[[70,0,70,0,70,0,70,0,70,0,70,358,70,716,70,716,70,716,70,716,70,716,138.5,716,207,716,207,716,207,716,207,716,207,716,207,418.5,207,121,360,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,535.5,60.5,558,0]],"O":[[380,728,442.4,728,494.88,711.68,508,707.6,520.5,702.5,558,687.2,588.84,663.8,609.4,648.2,627,629,644.6,609.8,658.84,587.32,680.2,553.6,694,512.5,698.6,498.8,702.28,484.4,717,426.8,717,358,717,294,701,237.68,697,223.6,692,210,677,169.2,654.62,135.06,639.7,112.3,621.5,92.5,603.3,72.7,582.54,56.42,551.4,32,514.5,15.5,502.2,10,489.44,5.6,438.4,-12.0,380,-12.0,320.8,-12,269.6,5.6,256.8,10.0,244.5,15.5,207.6,32,176.46,56.42,155.7,72.7,137.5,92.5,119.3,112.3,104.38,135.06,82,169.2,67,210,62,223.6,58,237.68,42,294,42,358,42,426.8,56.72,484.4,60.4,498.8,65,512.5,78.8,553.6,100.16,587.32,114.4,609.8,132,629,149.6,648.2,170.16,663.8,201,687.2,238.5,702.5,251,707.6,264.16,711.68,316.8,728,380,728],[364,607,347,607,327.5,593.5,323.6,590.8,319.66,587.72,303.9,575.4,287.5,557,279.3,547.8,271.42,537.56,259.6,522.2,248.5,504.5,237.4,486.8,227.74,468.02,221.3,455.5,215.5,442.5,203.9,416.5,196.14,390.5,194.2,384,192.5,377.5,184,345,184,316,184,268,199,230,204,217.333,210.278,205.889,222.833,183,240.5,165,258.167,147,279.833,134.556,290.667,128.333,302.5,123.5,338,109,380,109,421,109,456.5,123.5,468.333,128.333,479.167,134.556,500.833,147,518.5,165,536.167,183,548.722,205.889,555,217.333,560,230,575,268,575,316,575,345,564.5,377.5,562.4,384,559.98,390.5,550.3,416.5,535.5,442.5,528.1,455.5,520.06,468.02,508.0,486.8,494.5,504.5,481,522.2,466.96,537.56,457.6,547.8,448,557,428.8,575.4,410.88,587.72,406.4,590.8,402,593.5,380,607,364,607]],"D":[[70,0,70,0,70,0,70,0,70,0,70,358,70,716,177.5,716,285,716,356,716,414.5,706.5,473,697,519,678,565,659,599.25,629.625,633.5,600.25,656,560.5,678.5,520.75,689.75,470.125,701,419.5,701,358,701,283.6,683.36,225.4,671.6,186.6,652,155,642.2,139.2,630.64,125.04,595.96,82.56,545.44,54.84,528.6,45.6,510.0,38.0,472.8,22.8,429.36,13.68,364.2,0.0,285,0.0],[207,121,301,121,364.5,129,380.375,131,394.719,133.562,418.625,137.833,438.278,143.667,454,148.333,467,154,486.5,162.5,501.375,173.625,516.25,184.75,526.5,198.5,533.333,207.667,538.667,218.167,545.333,231.292,549.656,246.5,552.25,255.625,554,265.5,561,305,561,358,561,396,556,431,554.75,439.75,552.844,448.156,547.125,473.375,535.5,495.5,527.75,510.25,516.125,523.25,504.5,536.25,489,547.5,465.75,564.375,430.406,575.625,418.625,579.375,405.5,582.5,353,595,275,595,241,595,207,595]]},"Blood Serif":{"B":[[26,0,26,21,26,42,103,54,103,124,103,409,103,694,239.5,694,376,694,430,694,476.5,681.5,492,677.333,506.222,672,534.667,661.333,558,646,581.333,630.667,597.556,612,605.667,602.667,612,592.5,631,562,631,527,631,491,622,464,613,437,589,417.5,565,398,521.5,384,478,370,410,359,488,350,537,336,586,322,613,301,640,280,650,251,660,222,660,183,660,140,646.5,106,633,72,601.5,48,570,24,515,12,460,0,376,0],[248,71,269,71,290,71,350,71,392.844,77.469,407.125,79.625,419.5,82.5,444.25,88.25,462.375,98,480.5,107.75,492,121.5,497.75,128.375,502.062,136.469,515,160.75,515,196,515,241,488,268.5,474.5,282.25,453.125,292.375,431.75,302.5,402.5,309,344,322,248,322],[248,392,331.333,392,385.333,404,412.333,410,432,419,451.667,428,464.778,440.889,491,466.667,491,508,491,531,484,552,477,573,458.5,589,440,605,405,614,370,623,313,623,280.5,623,248,623]],"L":[[26,0,26,21,26,42,103,54,103,124,103,347,103,570,103,640,26,652,26,673,26,694,175,694,324,694,324,673,324,652,248,640,248,570,248,320.5,248,71,334.5,71,421,71,446,71,467.5,74.5,489,78,506,89,523,100,535,123.5,547,147,553,186,567.5,184,582,182,577.5,91,573,0]],"O":[[381,706,436,706,487,687.5,499.75,682.875,512.031,677.312,548.875,660.625,581.5,635.5,603.25,618.75,622.125,599.125,641,579.5,657,557,681,523.25,696.844,484.719,702.125,471.875,706.5,458.5,724,405,724,347,724,289,706.5,235.5,702.125,222.125,696.844,209.281,681,170.75,657,137,641,114.5,622.125,94.875,603.25,75.25,581.5,58.5,548.875,33.375,512.031,16.688,499.75,11.125,487,6.5,436,-12,381,-12,325,-12,274,6.5,261.25,11.125,248.969,16.688,212.125,33.375,179.5,58.5,157.75,75.25,138.875,94.875,120,114.5,104,137,80,170.75,64.156,209.281,58.875,222.125,54.5,235.5,37,289,37,347,37,405,54.5,458.5,58.875,471.875,64.156,484.719,80,523.25,104,557,120,579.5,138.875,599.125,157.75,618.75,179.5,635.5,212.125,660.625,248.969,677.312,261.25,682.875,274,687.5,325,706,381,706],[350,635,330,635,310.694,621.111,306.833,618.333,303,615,287.667,601.667,273.222,582.333,266,572.667,259,561.5,248.5,544.75,239.25,525.875,230,507,222,486,216.667,472,212.056,457.611,202.833,428.833,196.5,398.5,194.917,390.917,193.597,383.431,187,346,187,311,187,253,202,206.5,207,191,213.278,177,225.833,149,243.5,127,261.167,105,282.611,89.889,293.333,82.333,305,76.5,340,59,381,59,421,59,456,76.5,467.667,82.333,478.389,89.889,499.833,105,517.5,127,535.167,149,547.722,177,554,191,559,206.5,574,253,574,311,574,346,563,383.5,560.8,391,558.28,398.46,548.2,428.3,533,457.5,525.4,472.1,517.08,485.98,504.6,506.8,490.5,526,476.4,545.2,461.76,561.7,452,572.7,442,582.5,422,602.1,402.64,614.98,397.8,618.2,393,621,369,635,350,635]],"D":[[26,0,26,21,26,42,103,54,103,124,103,409,103,694,213.5,694,324,694,393,693.5,449.75,683.875,506.5,674.25,551,655.5,595.5,636.75,628.625,608.25,661.75,579.75,683.5,541.5,705.25,503.25,716.125,454.625,727,406,727,347,727,276.2,709.9,220.34,698.5,183.1,679.5,152.5,670,137.2,658.8,123.46,625.2,82.24,576.3,55.06,560,46.0,542,38.5,506,23.5,463.92,14.34,400.8,0.6,324,0.0],[248,71,334,71,393,80,407.75,82.25,421.094,85.188,443.333,90.083,461.667,96.889,476.333,102.333,488.5,109,506.75,119,520.875,132.125,535,145.25,545,161.5,551.667,172.333,556.889,184.667,563.417,200.083,567.688,217.844,570.25,228.5,572,240,579,286,579,347,579,391,574,432,572.75,442.25,570.875,452.094,565.25,481.625,554,507.5,546.5,524.75,535.375,539.875,524.25,555,509.5,568,487.375,587.5,454.844,600.531,444,604.875,432,608.5,384,623,311,623,279.5,623,248,623]]}};
  const sheets = [...flow.querySelectorAll("canvas")];
  const [back, front] = sheets.map(canvas => canvas.getContext("2d"));
  const cuts = stage.querySelector(".cuts");
  const tryLink = stage.querySelector(".try");
  const button = stage.querySelector("#pulse");
  const note = stage.querySelector("#pulse-note");
  const trace = button.querySelector(".trace use");
  const bpm = stage.querySelector("#bpm");
  const rate = stage.querySelector("#bpm-value");
  const wait = stage.querySelector("#interval");
  const steps = [...stage.querySelectorAll("[data-step]")];
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const contrast = matchMedia("(forced-colors: active)");
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

  const cutsByName = {
    blood: "Blood",
    "blood-mono": "Blood Mono",
    "blood-sans": "Blood Sans",
    "blood-serif": "Blood Serif",
  };

  // Run the displayed Blood program. Keep an equivalent clock on browsers
  // without WebAssembly, or when a network or content policy blocks the module.
  const bump = x => Math.max(0, 1 - x*x) ** 3;
  let interval = n => n < 40 || n > 180 ? 0 : Math.floor(60000 / n);
  let pressure = p => bump((p - .22) * 5) + .38 * bump((p - .56) * 4);
  let duration, frame, last, drag, mesh, loading;
  let visible = false, paused = false, chosen = 0, beat = 0;
  let slowFrames = 0, lighter = false;

  async function startClock() {
    try {
      const response = await fetch(flow.dataset.module);
      if (!response.ok) throw new Error();
      const { instance } = await WebAssembly.instantiate(await response.arrayBuffer());
      instance.exports.__wasm_call_ctors?.();
      ({ interval, pressure } = instance.exports);
      flow.dataset.clock = "blood";
      tempo();
    } catch {
      flow.dataset.clock = "fallback";
    }
  }

  function tempo() {
    const value = bpm.valueAsNumber;
    duration = interval(value);
    rate.value = bpm.value;
    wait.value = duration;
    const unit = value + " beats per minute";
    bpm.setAttribute("aria-valuetext", unit);
    bpm.style.setProperty("--amount", (value - 40) / 1.4 + "%");
    button.querySelector(".tempo").textContent = value + " bpm";
    steps[0].disabled = value === 40;
    steps[1].disabled = value === 180;
  }

  // The live heading supplies its own baseline, kerning and size. During
  // a change, draw only the five compatible Bold outlines in its place.
  let change;
  function measure(withLetters = false) {
    const rect = flow.getBoundingClientRect();
    const master = masters[cutsByName[stage.dataset.cut]];
    const unit = parseFloat(getComputedStyle(title).fontSize) / 1000;
    const letters = [...title.firstChild.data];
    const range = document.createRange();
    const starts = letters.map((_, i) => {
      range.setStart(title.firstChild, i);
      range.setEnd(title.firstChild, i+1);
      return range.getBoundingClientRect().left - rect.left;
    });

    // The second contour is the open space in O and D and the lower
    // bowl of B. Follow the actual shapes and their kerned positions.
    function center(i) {
      const xs = master[letters[i]][1].filter((_, j) => j % 2 === 0);
      return starts[i] + (Math.min(...xs) + Math.max(...xs)) * unit / 2;
    }
    const cap = Math.max(...master.B[0].filter((_, j) => j % 2 === 1)) * unit;
    const b = center(0), left = center(2);
    const guide = [cap, b, b + (left - b) * .59, left, center(3), center(4)];
    const result = { w: rect.width, h: rect.height, guide };
    if (withLetters) {
      const baseline = title.firstElementChild.getBoundingClientRect().top - rect.top;
      result.letters = letters.map((letter, i) => master[letter].map(path => path.map((v, j) =>
        j % 2 ? baseline - v * unit : starts[i] + v * unit)));
    }
    return result;
  }

  function finish() {
    change = null;
    flow.classList.remove("changing");
    outline.removeAttribute("d");
  }

  function drawLetters(word) {
    let d = "";
    for (const letter of word.letters) {
      for (const path of letter) {
        const [x, y, ...points] = path.map(v => Math.round(v * 100) / 100);
        d += "M" + x + " " + y + "Q" + points.join(" ") + "Z";
      }
    }
    outline.setAttribute("d", d);
  }

  function morph(now) {
    const { from, to } = change;
    change.start ??= now;
    const t = (now - change.start) / 640;
    if (t >= 1) {
      Object.assign(mesh, thread(to));
      finish();
      return;
    }
    // The leading edge reaches each letter, and the corresponding bend
    // of the thread, in reading order. Keep the current curves for reversals.
    const progress = from.letters.map((_, i) => {
      const u = clamp(t * 1.32 - .08 * i, 0, 1);
      return u * u * (3 - 2 * u);
    });
    const mix = (a, b, u) => a + u * (b-a);
    const guide = from.guide.map((v, i) => mix(v, to.guide[i], progress[i ? i-1 : 2]));
    const letters = from.letters.map((letter, i) => letter.map((path, j) =>
      path.map((v, k) => mix(v, to.letters[i][j][k], progress[i]))));
    change.current = { ...to, guide, letters };
    drawLetters(change.current);
    Object.assign(mesh, thread(change.current));
  }

  // A bundle of fine filaments twists around a curved centre line. Each
  // knot gives position, height, radius and rotation around the tangent.
  function thread({ w, h, guide }) {
    const [scale, b, open, left, right, end] = guide;
    const height = Math.min(h * .30, Math.max(h * .212, scale * .477));
    const points = [
      [-w*.17, -height*.67, height*.33, -.55],
      [0, -height*.162, height*.762, .33],
      [b, scale*.181, scale*.062, 1.77],
      [(open+b)*.5, -height*.183, height*.304, 2.18],
      [open, -height*.891, height*.454, 3.73],
      [left, -scale*.009, scale*.143, 4.763],
      [(left*.453+right*.547), height*.898, height*.391, 5.88],
      [right, scale*.084, scale*.101, 7.38],
      [(right+end)*.5, -height*.536, height*.44, 8.67],
      [end, -scale*.091, scale*.122, 10.924],
      [w, height*.463, height*.74, 12.398],
      [w*1.18, -height*.827, height*.28, 13.32],
    ];
    // Fixed subdivisions keep each mote on the same span as it stretches.
    const spans = [.17, .14, .10, .10, .10, .10, .10, .10, .10, .16, .18];
    const samples = [];
    for (let i = 0; i < points.length-1; i++) {
      const a = points[Math.max(0, i-1)], b = points[i];
      const c = points[i+1], d = points[Math.min(points.length-1, i+2)];
      const dx = c[0]-b[0];
      const n = Math.max(10, Math.ceil(w * spans[i] / 7));
      for (let j = 0; j < n; j++) {
        const t = j/n, u = 1-t;
        function sample(k) {
          const m = (c[k]-a[k]) * dx / (c[0]-a[0]) * (k === 1 && (i === 5 || i === 7) ? 1.53 : 1);
          const l = (d[k]-b[k]) * dx / (d[0]-b[0]) * (k === 1 && (i === 4 || i === 6) ? 1.53 : 1);
          return b[k]*(1+2*t)*u*u + c[k]*(1+2*u)*t*t + t*u*(u*m-t*l);
        }
        const px = b[0] + t*dx;
        if (px < -w*.12 || px > w*1.12) continue;
        samples.push({
          x: px, y: h/2 + sample(1), radius: sample(2), twist: sample(3), t: px/w,
          plane: i > 1 && i < 4 || i > 4 && i < 7 || i >= 9,
        });
      }
    }
    const bands = [];
    for (const p of samples) {
      if (!bands.length || bands.at(-1).front !== p.plane) {
        if (bands.length) bands.at(-1).points.push(p);
        bands.push({ front: p.plane, points: [] });
      }
      bands.at(-1).points.push(p);
    }
    return { samples, bands };
  }

  function geometry(word) {
    const {w,h} = word;
    const ratio = Math.min(devicePixelRatio, 2, Math.sqrt(1800000 / (w*h))) * (lighter ? .72 : 1);
    for (const canvas of sheets) {
      canvas.width = Math.round(w*ratio);
      canvas.height = Math.round(h*ratio);
    }
    for (const pen of [back, front]) {
      pen.setTransform(ratio, 0, 0, ratio, 0, 0);
      pen.lineJoin = "round";
      pen.lineCap = "round";
    }
    const count = clamp(Math.round(w*.055), 44, 90);
    const strands = [];
    const stride = lighter ? (count >= 60 ? 3 : 2) : 1;
    const factor = clamp(w/1240, .662, 1.31);
    for (let i = 0; i < count; i++) {
      if (i % stride && i !== count-1) continue;
      const s = 2*i/(count-1) - 1;
      const hot = (.5+.5*Math.cos(s*8.2+1.322))**3;
      const texture = .5 + .5*Math.sin(i*249.137);
      const ink = `rgb(${133+129*hot+62*texture} ${3+42*hot} ${17+41*hot})`;
      const width = (.59+texture*.99) * factor * (1 + .26 * (stride-1));
      strands.push({s, ink, width, offset: Math.sin(i*212)*.018});
    }
    // A repeatable scatter. More distant motes are smaller and slower.
    let seed = 4843;
    const random = () => ((seed = (Math.imul(seed, 1664525)+1013904223) >>> 0) / 4294967296);
    const cells = [];
    const motes = Math.round(w * (lighter ? .68 : 1.28));
    for (let i = 0; i < motes; i++) {
      const size = random()**3;
      cells.push({
        phase: random(), speed: .08 + random()*.099 + size*.039,
        s: (random()-.5)*2.4, spread: random()**2*(random()-.5)*1.66,
        radius: (.403+size*1.177)*factor, light: random() > .886,
      });
    }
    return { w, h, ...thread(word), strands, cells };
  }

  function ribbon(pen, points, color, width, offset) {
    pen.beginPath();
    for (const p of points) pen.lineTo(p.x, p.axis+p.r*offset-p.band*width);
    for (let i = points.length-1; i >= 0; i--) {
      const p = points[i];
      pen.lineTo(p.x, p.axis+p.r*offset+p.band*width);
    }
    pen.closePath();
    pen.fillStyle = color;
    pen.fill();
  }

  function paint() {
    if (!mesh || contrast.matches) return;
    const {w,h,samples,strands,cells,bands} = mesh;
    trace.setAttribute("stroke-dashoffset", 10 - (beat % 1) * 110);
    for (const pen of [back, front]) pen.clearRect(0, 0, w+1, h+1);
    for (const p of samples) {
      const wave = pressure((beat - 1.31*p.t + 2) % 1);
      const angle = p.twist + .511*Math.sin(beat*.883 - p.t*11) + .194*wave;
      const radius = p.radius * (1 + .196*wave);
      p.cy = p.y + p.radius*(.204*Math.sin(beat*1.266 - p.t*16) - .193*wave);
      p.fan = radius*Math.cos(angle);
      p.fold = radius*Math.sin(angle);
      p.ripple = radius*.111*Math.sin(beat*1.433 - p.t*20);
      p.axis = p.cy + .305*p.fold;
      p.band = .496 * Math.hypot(p.fan,p.fold*.36);
      p.r = radius;
      p.wave = wave;
    }
    for (const band of bands) {
      const ctx = band.front ? front : back;
      if (band.front) {
        for (let j=0; j<7; j++) ribbon(ctx, band.points, "#15080c0d", 1.003+j*.122, .114+j*.014);
      }
      ribbon(ctx, band.points, "#650011bb", .95, 0);
      ribbon(ctx, band.points, "#95000d", .724, -.016);
      ribbon(ctx, band.points, "#cd000f", .474, -.044);
    }
    for (const strand of strands) {
      const {s, ink, width, offset} = strand;
      for (const pen of [back, front]) {
        pen.lineWidth = width;
        pen.strokeStyle = ink;
        pen.beginPath();
      }
      const curl = .419*(1-s*s) + offset + .125*Math.sin(s*7.7);
      let prev = null;
      for (const p of samples) {
        const dy = s*p.fan + curl*p.fold + s*s*p.ripple;
        const z = (curl*p.fan - s*p.fold)/w;
        const x = p.x + z * .253 * (p.x-w/2);
        const y = p.cy + dy*(1+z);
        const pen = p.plane ? front : back;
        if (prev && pen !== prev) {
          prev.lineTo(x, y);
          pen.moveTo(x, y);
        } else pen.lineTo(x, y);
        prev = pen;
      }
      back.stroke();
      front.stroke();
    }
    const glint = front.createLinearGradient(0,0,w,0);
    for (let j=0; j<=24; j++) {
      const light = pressure((beat - 1.31*j/24 + 2)%1);
      glint.addColorStop(j/24, `rgb(255 87 63 / ${.54*light})`);
    }
    for (const band of bands) ribbon(band.front ? front : back, band.points, glint, .484, -.022);
    for (const light of [false, true]) {
      for (const ctx of [front, back]) {
        ctx.fillStyle = light ? "#ffb681cf" : "#ff2636cf";
        ctx.beginPath();
      }
      for (const cell of cells) {
        if (cell.light !== light) continue;
        const pos = ((cell.phase + beat*cell.speed)%1)*(samples.length-1);
        const n = Math.floor(pos), f = pos-n;
        const a = samples[n], b = samples[n+1];
        const x = a.x + (b.x-a.x)*f;
        const s = cell.s;
        const curl = .419*(1-s*s)+.125*Math.sin(s*7.7);
        const v = a.cy + s*a.fan + curl*a.fold + a.ripple*s*s + cell.spread*a.r;
        const y = v*(1-f) + (b.cy + s*b.fan + curl*b.fold + b.ripple*s*s + cell.spread*b.r)*f;
        const ctx = a.plane ? front : back;
        const r = cell.radius*(.89+.33*a.wave);
        ctx.moveTo(x+r, y);
        ctx.arc(x, y, r, 0, Math.PI*2);
      }
      front.fill();
      back.fill();
    }
  }

  function canMove() {
    return visible && !motion.matches && !contrast.matches && !document.hidden && !stage.inert;
  }

  function play(now) {
    frame = null;
    if (!canMove()) return;
    if (!paused && last != null) {
      const elapsed = Math.max(0, now-last);
      beat += Math.min(100, elapsed)/duration;
      // Ease sustained rasterization pressure without touching the type,
      // changing the clock or making a single dropped frame change the art.
      if (!lighter && !change) {
        slowFrames = elapsed > 48 ? slowFrames + 1 : 0;
        if (slowFrames === 12) {
          lighter = true;
          mesh = geometry(measure());
        }
      }
    }
    last = now;
    if (change) morph(now);
    paint();
    if (!paused || change) frame = requestAnimationFrame(play);
  }

  function sync() {
    cancelAnimationFrame(frame);
    last = frame = null;
    if (change && !canMove()) finish();
    if (!back || !front || contrast.matches) {
      button.hidden = true;
      flow.classList.remove("live");
      return;
    }
    button.hidden = false;
    flow.classList.add("live");
    button.classList.toggle("still", paused || motion.matches);
    const action = motion.matches ? "Step through pulse" : paused ? "Play pulse" : "Pause pulse";
    button.setAttribute("aria-label", action);
    button.title = action;
    note.textContent = (motion.matches ? "Activate to step through the stills." : "Click the word to pause or resume.") +
      " Drag across it to adjust the pulse. Use the slider in Blood Sans to set a precise rate.";
    if (!visible || document.hidden || stage.inert) return;
    if (!flow.clientWidth || !flow.clientHeight) return;
    const word = measure();
    slowFrames = 0;
    if (motion.matches || !mesh || word.w !== mesh.w || word.h !== mesh.h) lighter = false;
    if (change && (word.w !== change.to.w || word.h !== change.to.h)) finish();
    mesh = geometry(change?.current || word);
    paint();
    if (canMove() && (!paused || change)) frame = requestAnimationFrame(play);
  }

  function toggle() {
    if (motion.matches) beat += .25;
    else paused = !paused;
    sync();
  }

  function underline() {
    const selected = cuts.querySelector('[aria-pressed="true"]');
    cuts.style.setProperty("--offset", selected.offsetLeft + "px");
    cuts.style.setProperty("--length", selected.offsetWidth + "px");
  }

  async function select(cut) {
    const ticket = ++chosen;
    const key = cut.dataset.cut;
    const family = cutsByName[key];
    if (document.fonts?.size) {
      try {
        await document.fonts.load(`700 64px "${family}"`);
      } catch {
        cut.disabled = true;
        return;
      }
    }
    if (chosen !== ticket || stage.dataset.cut === key) return;
    const current = cutsByName[stage.dataset.cut];
    const ready = document.fonts?.check(`700 64px "${current}"`) && masters[family] && masters[current];
    const from = ready && canMove() && back && front && (change?.current || measure(true));
    stage.dataset.cut = key;
    if (from) {
      change = { from, current: from, to: measure(true) };
      drawLetters(from);
      flow.classList.add("changing");
    }
    for (const option of cuts.children) option.setAttribute("aria-pressed", option === cut);
    cuts.classList.add("moving");
    underline();
    tryLink.dataset.family = key;
    tryLink.querySelector("span").textContent = "Try " + (key === "blood" ? "Blood" : cut.textContent);
    sync();
  }

  for (const cut of cuts.children) cut.addEventListener("click", () => select(cut));
  cuts.hidden = false;
  new ResizeObserver(underline).observe(cuts);
  underline();
  button.addEventListener("click", toggle);
  bpm.addEventListener("input", tempo);
  for (const step of steps) step.addEventListener("click", () => {
    bpm.stepUp(Number(step.dataset.step));
    tempo();
  });
  bpm.parentElement.hidden = false;
  tempo();

  flow.addEventListener("pointerdown", e => {
    if (!flow.classList.contains("live") || !e.isPrimary || e.button) return;
    flow.setPointerCapture(e.pointerId);
    drag = { id: e.pointerId, start: e.clientX, bpm: bpm.valueAsNumber, moved: false };
  });
  flow.addEventListener("pointermove", e => {
    if (drag?.id !== e.pointerId) return;
    const dx = e.clientX - drag.start;
    if (!drag.moved && Math.abs(dx) < 5) return;
    drag.moved = true;
    bpm.value = Math.round(drag.bpm + dx*210/flow.clientWidth);
    tempo();
    if (paused || motion.matches) {
      beat = bpm.valueAsNumber/23;
      paint();
    }
  });
  flow.addEventListener("pointerup", e => {
    if (drag?.id === e.pointerId && !drag.moved) toggle();
    drag = null;
  });
  flow.addEventListener("lostpointercapture", () => drag = null);
  const onView = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) loading ||= startClock();
      if (entry.target === flow) {
        visible = entry.isIntersecting;
        sync();
      }
    }
  });
  onView.observe(flow);
  onView.observe(bpm);
  const size = new ResizeObserver(() => { if (visible) sync(); });
  size.observe(flow);
  size.observe(title);
  // Reversing a collection switch can reactivate a still-visible stage.
  new MutationObserver(() => {
    if (!stage.inert && visible) sync();
  }).observe(stage, { attributeFilter: ["inert"] });
  stage.addEventListener("retire", () => {
    visible = false;
    drag = mesh = null;
    sync();
  });
  document.addEventListener("visibilitychange", sync);
  motion.addEventListener("change", sync);
  contrast.addEventListener("change", sync);
})();
